package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.EconomyCurrency;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.PlayerId;
import ca.emilybelnavis.mcmods.economy.api.Identifiers.WorldId;
import ca.emilybelnavis.mcmods.economy.storage.FoundationStore;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.*;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/**
 * Read-only, worker-confined index of immutable releases. Use the authenticated service entry
 * point.
 */
public final class MarketRegistryQueries {
  public static final int MAX_PAGE_BYTES = 16384;
  private static final Pattern KEY = Pattern.compile("[a-z][a-z0-9_-]{0,63}");
  private static final Gson JSON = new Gson();

  public enum Kind {
    LISTING,
    SECURITY,
    SHARE_CLASS,
    COMPANY,
    VENUE
  }

  public enum Status {
    ACTIVE,
    RETIRED,
    SEED_UNAVAILABLE,
    CALENDAR_UNAVAILABLE,
    RULE_UNAVAILABLE
  }

  public record Request(
      Kind kind,
      String exactId,
      String prefix,
      String venue,
      Status status,
      long effectiveMillis,
      long generation,
      int pageSize,
      String cursor) {
    public Request {
      if (kind == null
          || generation < 0
          || pageSize < 1
          || pageSize > 32
          || exactId != null && (!KEY.matcher(exactId).matches() || prefix != null)
          || venue != null && !KEY.matcher(venue).matches()
          || prefix != null
              && (prefix.length() > 64
                  || prefix.getBytes(StandardCharsets.UTF_8).length > 64
                  || !StandardCharsets.UTF_8.newEncoder().canEncode(prefix)
                  || prefix.codePoints().anyMatch(Character::isISOControl)))
        throw failure("INVALID_QUERY");
      if (cursor != null && cursor.length() > 160) throw failure("CURSOR_INVALID");
    }
  }

  public record Row(
      Kind kind,
      String key,
      String listingId,
      String securityId,
      String shareClassId,
      String companyId,
      String venue,
      String symbol,
      String label,
      Boolean primary,
      EconomyCurrency currency,
      InstrumentRules.Ratio quoteMajorUnits,
      Set<Status> statuses,
      String evidenceDigest,
      List<String> peers) {
    public Row {
      statuses = Collections.unmodifiableSet(EnumSet.copyOf(statuses));
      peers = List.copyOf(peers);
    }
  }

  public record Page(
      long generation,
      String digest,
      long ruleGeneration,
      String ruleDigest,
      long effectiveMillis,
      List<Row> rows,
      String nextCursor) {
    public Page {
      rows = List.copyOf(rows);
    }
  }

  private record Position(long generation, boolean superseded, String last) {}

  private record ReleaseKey(WorldId world, long generation) {}

  private record Release(
      CatalogPublication.Published publication,
      RegistryManifest rules,
      EnumMap<Kind, NavigableMap<String, List<CatalogManifest.Reference>>> index) {}

  private final byte[] secret = new byte[32];
  private final LinkedHashMap<ReleaseKey, Release> recent = new LinkedHashMap<>(4, 0.75f, true);

  public MarketRegistryQueries() {
    new SecureRandom().nextBytes(secret);
  }

  public Page query(FoundationStore store, PlayerId actor, Request request) {
    if (actor == null) throw failure("UNAUTHORIZED");
    Objects.requireNonNull(request);
    WorldId world = store.snapshot().worldId();
    Position position = request.cursor() == null ? null : decode(world, actor, request);
    long generation;
    boolean superseded;
    if (position == null) {
      long atInstant =
          store.transaction(
              tx -> {
                var found =
                    tx.query(
                        "SELECT generation FROM market_catalog_generations WHERE effective_ms<=? ORDER BY effective_ms DESC LIMIT 1",
                        List.of(Long.toString(request.effectiveMillis())),
                        1);
                if (found.isEmpty()) throw failure("GENERATION_UNAVAILABLE");
                return Long.parseLong(found.getFirst().get("generation"));
              });
      generation = request.generation() == 0 ? atInstant : request.generation();
      superseded = generation < atInstant;
    } else {
      generation = position.generation();
      superseded = position.superseded();
    }
    var release = release(store, generation);
    var publication = release.publication();
    if (request.effectiveMillis() < publication.effectiveMillis())
      throw failure("GENERATION_UNAVAILABLE");
    var index = release.index().get(request.kind());
    if (request.exactId() != null) {
      if (!index.containsKey(request.exactId())) throw failure("UNKNOWN_ID");
      index = index.subMap(request.exactId(), true, request.exactId(), true);
    }
    if (position != null) index = index.tailMap(position.last(), false);
    var rows = new ArrayList<Row>();
    var calendars = new HashMap<String, VenueCalendar.Status>();
    String cursor = null;
    // Bound the UTF-8 JSON page, including a conservative allowance for metadata and the signed
    // cursor.
    int bytes = 1024;
    for (var item : index.entrySet()) {
      Row row =
          project(request, item.getKey(), item.getValue(), release.rules(), calendars, superseded);
      if (row == null) continue;
      int size = JSON.toJson(row).getBytes(StandardCharsets.UTF_8).length + 1;
      if (rows.size() == request.pageSize() || bytes + size > MAX_PAGE_BYTES) {
        if (rows.isEmpty()) throw failure("OVERFLOW");
        cursor =
            encode(
                world, actor, request, new Position(generation, superseded, rows.getLast().key()));
        break;
      }
      bytes += size;
      rows.add(row);
    }
    return new Page(
        generation,
        publication.manifest().digest(),
        publication.ruleGeneration(),
        release.rules().digest(),
        request.effectiveMillis(),
        rows,
        cursor);
  }

  RegistryManifest rules(FoundationStore store, long generation) {
    return release(store, generation).rules();
  }

  String route(FoundationStore store, long generation, String from, String to) {
    var listings = release(store, generation).index().get(Kind.LISTING).get(from);
    return listings == null ? null : listings.getFirst().routes().get(to);
  }

  private Release release(FoundationStore store, long generation) {
    var key = new ReleaseKey(store.snapshot().worldId(), generation);
    var cached = recent.get(key);
    if (cached != null) return cached;
    var publication =
        CatalogPublication.generation(store, generation)
            .orElseThrow(() -> failure("GENERATION_UNAVAILABLE"));
    var rules =
        RegistryPublication.generation(store, publication.ruleGeneration())
            .orElseThrow(() -> failure("GENERATION_UNAVAILABLE"))
            .manifest();
    if (!publication.manifest().ruleDigest().equals(rules.digest()))
      throw failure("MANIFEST_MISMATCH");
    var index =
        new EnumMap<Kind, NavigableMap<String, List<CatalogManifest.Reference>>>(Kind.class);
    for (Kind kind : Kind.values()) index.put(kind, new TreeMap<>());
    for (var item : publication.manifest().references()) {
      for (Kind kind : Kind.values()) {
        String id =
            switch (kind) {
              case LISTING -> item.listing();
              case SECURITY -> item.security();
              case SHARE_CLASS -> item.shareClass();
              case COMPANY -> item.company();
              case VENUE -> item.venue();
            };
        index.get(kind).computeIfAbsent(id, ignored -> new ArrayList<>()).add(item);
      }
    }
    for (String historical : CatalogManifest.HISTORICAL_ONLY)
      index.get(Kind.COMPANY).put(historical, List.of());
    var loaded = new Release(publication, rules, index);
    if (recent.size() >= 2) recent.pollFirstEntry();
    recent.put(key, loaded);
    return loaded;
  }

  private static Row project(
      Request q,
      String key,
      List<CatalogManifest.Reference> references,
      RegistryManifest rules,
      Map<String, VenueCalendar.Status> calendars,
      boolean superseded) {
    if (references.isEmpty()) {
      if (q.venue() != null
          || q.status() != null && q.status() != Status.RETIRED
          || !prefix(key, q.prefix())) return null;
      return new Row(
          q.kind(),
          key,
          null,
          null,
          null,
          key,
          null,
          null,
          key,
          null,
          null,
          null,
          Set.of(Status.RETIRED),
          null,
          List.of());
    }
    CatalogManifest.Reference first = null;
    var statuses = EnumSet.noneOf(Status.class);
    for (var ref : references) {
      if (q.venue() != null && !q.venue().equals(ref.venue())) continue;
      String label =
          switch (q.kind()) {
            case VENUE -> key;
            case COMPANY -> ref.issuer();
            default -> ref.display();
          };
      if (!prefix(key, q.prefix())
          && !prefix(label, q.prefix())
          && !(q.kind() == Kind.LISTING && prefix(ref.symbol(), q.prefix()))) continue;
      var local =
          EnumSet.of(superseded && q.kind() == Kind.LISTING ? Status.RETIRED : Status.ACTIVE);
      if (ref.seedUnavailable()) local.add(Status.SEED_UNAVAILABLE);
      if (rules.instruments().listing(ref.listing(), q.effectiveMillis()).isEmpty())
        local.add(Status.RULE_UNAVAILABLE);
      if (calendars.computeIfAbsent(
              ref.venue(), id -> rules.calendar().lookup(id, q.effectiveMillis()).status())
          == VenueCalendar.Status.CALENDAR_UNAVAILABLE) local.add(Status.CALENDAR_UNAVAILABLE);
      if (q.status() != null && !local.contains(q.status())) continue;
      statuses.addAll(local);
      if (first == null || first.listing().compareTo(ref.listing()) > 0) first = ref;
    }
    if (first == null) return null;
    return switch (q.kind()) {
      case LISTING -> {
        var terms = rules.instruments().listing(first.listing(), q.effectiveMillis());
        yield new Row(
            q.kind(),
            key,
            key,
            first.security(),
            first.shareClass(),
            first.company(),
            first.venue(),
            first.symbol(),
            first.display(),
            first.primary(),
            terms.map(InstrumentRules.Listing::currency).orElse(first.currency()),
            terms.map(InstrumentRules.Listing::quoteMajorUnits).orElse(first.unit()),
            statuses,
            first.evidenceDigest(),
            first.routes().keySet().stream().sorted().toList());
      }
      case SECURITY, SHARE_CLASS ->
          new Row(
              q.kind(),
              key,
              null,
              first.security(),
              first.shareClass(),
              first.company(),
              null,
              null,
              first.display(),
              null,
              null,
              null,
              statuses,
              null,
              List.of());
      case COMPANY ->
          new Row(
              q.kind(),
              key,
              null,
              null,
              null,
              key,
              null,
              null,
              first.issuer(),
              null,
              null,
              null,
              statuses,
              null,
              List.of());
      case VENUE ->
          new Row(
              q.kind(), key, null, null, null, null, key, null, key, null, null, null, statuses,
              null, List.of());
    };
  }

  private static boolean prefix(String value, String prefix) {
    return prefix == null || value.regionMatches(true, 0, prefix, 0, prefix.length());
  }

  private Position decode(WorldId world, PlayerId actor, Request request) {
    String[] parts = request.cursor().split("\\.", -1);
    if (parts.length != 4
        || !parts[0].matches("[1-9][0-9]{0,18}")
        || !Set.of("0", "1").contains(parts[1])
        || !KEY.matcher(parts[2]).matches()) throw failure("CURSOR_INVALID");
    long generation;
    try {
      generation = Long.parseLong(parts[0]);
    } catch (NumberFormatException invalid) {
      throw failure("CURSOR_INVALID");
    }
    var position = new Position(generation, parts[1].equals("1"), parts[2]);
    if ((request.generation() != 0 && request.generation() != generation)
        || !MessageDigest.isEqual(
            request.cursor().getBytes(StandardCharsets.UTF_8),
            encode(world, actor, request, position).getBytes(StandardCharsets.UTF_8)))
      throw failure("CURSOR_INVALID");
    return position;
  }

  private String encode(WorldId world, PlayerId actor, Request q, Position position) {
    // JSON is an unambiguous encoding of nullable fields, including arbitrary Unicode prefixes.
    var fields =
        Arrays.asList(
            "registry-page-v1:binary-ascending",
            world.value(),
            actor.value(),
            q.kind(),
            q.exactId(),
            q.prefix(),
            q.venue(),
            q.status(),
            q.effectiveMillis(),
            position.generation(),
            q.pageSize(),
            position.superseded(),
            position.last());
    try {
      Mac mac = Mac.getInstance("HmacSHA256");
      mac.init(new SecretKeySpec(secret, "HmacSHA256"));
      String signature =
          Base64.getUrlEncoder()
              .withoutPadding()
              .encodeToString(mac.doFinal(JSON.toJson(fields).getBytes(StandardCharsets.UTF_8)));
      return position.generation()
          + "."
          + (position.superseded() ? "1" : "0")
          + "."
          + position.last()
          + "."
          + signature;
    } catch (GeneralSecurityException missing) {
      throw new IllegalStateException(missing);
    }
  }

  private static IllegalArgumentException failure(String code) {
    return new IllegalArgumentException(code);
  }
}
