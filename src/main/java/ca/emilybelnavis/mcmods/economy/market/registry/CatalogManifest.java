package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.EconomyCurrency;
import java.math.BigDecimal;
import java.net.URI;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Pattern;

/**
 * Frozen launch roster with independently reviewed, content-addressed source and rights dossiers.
 */
public final class CatalogManifest {
  public static final int MAX_ROWS = 801;
  public static final int MAX_ROW_BYTES = 4096;
  public static final int MAX_BYTES = MAX_ROWS * MAX_ROW_BYTES;
  private static final Pattern KEY = Pattern.compile("[a-z][a-z0-9_-]{0,63}");
  private static final Pattern SHA = Pattern.compile("[0-9a-f]{64}");
  private static final Pattern NUMBER = Pattern.compile("0|[1-9][0-9]{0,18}");
  private static final Pattern PRICE =
      Pattern.compile("(?:0|[1-9][0-9]{0,17})(?:\\.[0-9]{0,11}[1-9])?");
  private static final LocalDate CUTOFF = LocalDate.of(2026, 11, 13);
  private static final String SELECTION =
      "cf0007a838645e265c7865e9c879144691e52b0880aa944183cbed4be83949b8";
  private static final String REVIEWED_FIGIS =
      "c0ae7661868432784030ebb121279cbeece5f88712c5051d193a36fd812625f2";
  private static final String ORIGINALS =
      "181cf2763427b71c9eda103f51542e5d240fb7da1fd6f1ab0905fa7de2f4d87e";
  private static final String ORIGINAL_SEEDS =
      "142bf16a2a3385c2c9e2c08c7f68b7f729105ed6753ebcda62aa472155e2c5dd";
  private static final Set<String> PRICED_ORIGINALS =
      Set.of(
          "alphablock",
          "bank_of_overworld",
          "birchshire_hathaway",
          "boating",
          "broadcobble",
          "cavepillar",
          "cityblock_group",
          "delve_technologies",
          "elytra_lily",
          "envidia_emeralds",
          "exxonmagma_holdings",
          "golden_apple",
          "home_deepslate",
          "ingotel",
          "jpmorgan_chest",
          "lode_s",
          "meta_portals",
          "mineazon",
          "minecrosoft",
          "netherflix",
          "oreacle",
          "teslava",
          "united_elytra_holdings",
          "unitedhearts_group",
          "wells_farmland");
  static final Set<String> HISTORICAL_ONLY =
      Set.of(
          "fannie_mine",
          "freddie_map",
          "energy_hopper",
          "enterprise_potions_partners",
          "plains_grass_partners");

  // The release is already bound to the exact 800 approved slots. These seven separately reviewed
  // issuer pairs constrain mappings that would otherwise pass ordinary per-instrument validation.
  private static final Map<String, String> HK_PEERS =
      Map.of(
          "00005",
          "london\tHSBA",
          "00728",
          "shanghai\t601728",
          "00914",
          "shanghai\t600585",
          "00981",
          "shanghai\t688981",
          "01211",
          "shenzhen\t002594",
          "01288",
          "shanghai\t601288",
          "02318",
          "shanghai\t601318");

  private record Identity(String company, String shareClass, String security, String listing) {}

  private record Entry(
      String slot,
      String venue,
      String symbol,
      Identity id,
      String figi,
      String classFigi,
      String issuer,
      String display,
      boolean primary,
      EconomyCurrency currency,
      InstrumentRules.Ratio unit,
      String tickRule,
      String lot,
      Map<String, String> routes,
      String encoded) {}

  private final List<String> rows;
  private final Map<String, Entry> entries;
  private final String digest;
  private final String ruleDigest;
  private final long effectiveMillis;

  private CatalogManifest(
      String header, String ruleDigest, long effectiveMillis, TreeMap<String, Entry> listings) {
    var ordered = new ArrayList<String>(MAX_ROWS);
    ordered.add(header);
    listings.values().forEach(entry -> ordered.add(entry.encoded()));
    this.rows = List.copyOf(ordered);
    this.entries = Map.copyOf(listings);
    this.ruleDigest = ruleDigest;
    this.effectiveMillis = effectiveMillis;
    StringBuilder canonical = new StringBuilder("{\"format\":\"b1-catalog-v1\",\"rows\":[");
    for (int i = 0; i < rows.size(); i++) {
      if (i > 0) canonical.append(',');
      canonical
          .append('"')
          .append(rows.get(i).replace("\\", "\\\\").replace("\"", "\\\""))
          .append('"');
    }
    this.digest = sha256(canonical.append("]}").toString());
  }

  public static CatalogManifest compile(List<String> input) {
    require(input != null && input.size() == MAX_ROWS, "CATALOG_COUNT");
    String header = null;
    var records = new ArrayList<String[]>(800);
    for (String line : input) {
      require(
          line != null
              && !line.isEmpty()
              && line.length() <= MAX_ROW_BYTES
              && line.chars().allMatch(c -> c >= 32 && c <= 126),
          "CATALOG_ROW_BOUND");
      String[] fields = line.split("\\|", -1);
      if ("RELEASE".equals(fields[0])) {
        require(header == null && fields.length == 7 && "1".equals(fields[1]), "CATALOG_HEADER");
        header = line;
      } else {
        require("LIST".equals(fields[0]) && fields.length == 31, "CATALOG_LIST_FIELDS");
        records.add(fields);
      }
    }
    require(header != null && records.size() == 800, "CATALOG_HEADER");
    String[] h = header.split("\\|", -1);
    String ruleDigest = hashField(h[2]);
    long effective = number(h[3], false);
    hashField(h[4]);
    hashField(h[5]);
    key(h[6]);
    LocalDate effectiveDate = Instant.ofEpochMilli(effective).atZone(ZoneOffset.UTC).toLocalDate();
    var listings = new TreeMap<String, Entry>();
    var slots = new HashMap<String, Entry>();
    var figis = new TreeSet<String>();
    var originals = new TreeSet<String>();
    var seeds = new TreeSet<String>();
    var classOwners = new HashMap<String, String>();
    var securities = new HashMap<String, String>();
    var figures = new HashMap<String, String>();
    var reverseFigures = new HashMap<String, String>();
    var securityByClass = new HashMap<String, String>();
    var primaries = new HashSet<String>();
    for (String[] fields : records) {
      Entry entry = entry(fields, effectiveDate);
      Identity id = entry.id();
      require(
          listings.putIfAbsent(id.listing(), entry) == null
              && slots.putIfAbsent(entry.slot(), entry) == null,
          "CATALOG_DUPLICATE_LISTING");
      require(!HISTORICAL_ONLY.contains(id.company()), "HISTORICAL_ID_REUSE");
      associate(classOwners, id.shareClass(), id.company());
      associate(securities, id.security(), id.shareClass());
      associate(securityByClass, id.shareClass(), id.security());
      associate(figures, id.shareClass(), entry.classFigi());
      associate(reverseFigures, entry.classFigi(), id.shareClass());
      require(!entry.primary() || primaries.add(id.security()), "CATALOG_MULTIPLE_PRIMARIES");
      figis.add(String.join("\t", entry.slot(), entry.figi(), entry.classFigi()));
      if ("PRESERVED".equals(fields[30])) {
        originals.add(String.join("\t", entry.slot(), id.company(), entry.display()));
        if (PRICED_ORIGINALS.contains(id.company())) {
          require("PRICED".equals(fields[20]), "ORIGINAL_SEED_MISSING");
          seeds.add(
              String.join(
                  "\t",
                  id.company(),
                  id.listing(),
                  id.security(),
                  fields[13],
                  fields[14],
                  fields[15],
                  fields[21],
                  fields[22],
                  fields[23]));
        }
      } else {
        require("NEW".equals(fields[30]), "CATALOG_ID_DISPOSITION");
      }
    }
    require(hashSet(slots.keySet()).equals(SELECTION), "CATALOG_APPROVED_SLOTS");
    require(hashSet(figis).equals(REVIEWED_FIGIS), "CATALOG_INSTRUMENT_IDENTITIES");
    require(
        hashSet(originals).equals(ORIGINALS) && hashSet(seeds).equals(ORIGINAL_SEEDS),
        "CATALOG_ORIGINAL_IDENTITIES");
    for (Entry entry : listings.values()) {
      for (String peer : entry.routes().keySet())
        require(
            listings.containsKey(peer) && !peer.equals(entry.id().listing()),
            "CATALOG_ROUTE_ENDPOINT");
    }
    for (var pair : HK_PEERS.entrySet()) {
      Entry hk = slots.get("hong_kong\t" + pair.getKey()), peer = slots.get(pair.getValue());
      require(hk.id().company().equals(peer.id().company()), "CATALOG_SPLIT_ISSUER");
      if ("00005".equals(hk.symbol()))
        require(!hk.primary() && peer.primary(), "CATALOG_HSBC_PRIMARY");
    }
    // The approved pairs are disjoint. Any additional merger reduces the issuer count further.
    require(
        new HashSet<>(classOwners.values()).size() == slots.size() - HK_PEERS.size(),
        "CATALOG_ISSUER_GROUPING");
    return new CatalogManifest(header, ruleDigest, effective, listings);
  }

  private static Entry entry(String[] f, LocalDate effectiveDate) {
    String venue = key(f[1]);
    require(!f[2].isBlank() && f[2].equals(f[2].strip()) && f[2].length() <= 32, "CATALOG_SYMBOL");
    Identity id = new Identity(key(f[6]), key(f[5]), key(f[4]), key(f[3]));
    require(
        f[7].matches("[A-Z]{2}G[A-Z0-9]{8}[0-9]") && f[8].matches("[A-Z]{2}G[A-Z0-9]{8}[0-9]"),
        "CATALOG_FIGI");
    String issuer = label(f[9]), display = label(f[10]);
    label(f[11]);
    require(Set.of("PRIMARY", "SECONDARY").contains(f[12]), "CATALOG_LISTING_ROLE");
    EconomyCurrency currency = EconomyCurrency.fromCode(f[13]);
    var unit = new InstrumentRules.Ratio(number(f[14], true), number(f[15], true));
    require(!f[16].isBlank() && !f[16].equals("-"), "CATALOG_TICK_RULE");
    String lot = f[17];
    String[] lotTerms = lot.split(":", -1);
    require(lotTerms.length <= 2, "CATALOG_LOT");
    long increment = number(lotTerms[0], true);
    if (lotTerms.length == 2) {
      long minimum = number(lotTerms[1], true);
      require(minimum > increment && minimum % increment == 0, "CATALOG_LOT");
    }
    if ("UNAVAILABLE".equals(f[18])) require("-".equals(f[19]), "CATALOG_SHARE_DATE");
    else {
      number(f[18], false);
      require(!date(f[19]).isAfter(effectiveDate), "CATALOG_SHARE_DATE");
    }
    if ("SEED_UNAVAILABLE".equals(f[20])) {
      require(
          "-".equals(f[21]) && "-".equals(f[22]) && "-".equals(f[23]), "CATALOG_SEED_UNAVAILABLE");
    } else {
      require(
          PRICE.matcher(f[21]).matches() && new BigDecimal(f[21]).signum() > 0,
          "CATALOG_SEED_CLOSE");
      LocalDate session = date(f[22]);
      require(
          ("PRICED".equals(f[20]) && session.equals(CUTOFF))
              || ("CARRIED_FORWARD".equals(f[20]) && session.isBefore(CUTOFF)),
          "CATALOG_SEED_DATE");
      require(
          !session.isAfter(effectiveDate)
              && Set.of("UNADJUSTED", "RECONCILED_TO_CUTOFF").contains(f[23]),
          "CATALOG_SEED_BASIS");
    }
    Map<String, String> routes = new TreeMap<>();
    if (!"UNSUPPORTED".equals(f[24])) {
      String prior = "";
      for (String route : f[24].split(",", -1)) {
        String[] parts = route.split("=", -1);
        require(
            parts.length == 2 && Set.of("ELIGIBLE", "RESTRICTED").contains(parts[1]),
            "CATALOG_ROUTE");
        String peer = key(parts[0]);
        require(prior.compareTo(peer) < 0, "CATALOG_ROUTE_ORDER");
        prior = peer;
        routes.put(peer, parts[1]);
      }
    }
    dossier(f[25], f[26]);
    dossier(f[27], f[28]);
    require(
        Set.of("OWNER_DIRECTED_PRIVATE_USE", "PERSONAL_USE_APPROVED", "REDISTRIBUTION_APPROVED")
            .contains(f[29]),
        "CATALOG_SOURCE_RIGHTS");
    return new Entry(
        venue + "\t" + f[2],
        venue,
        f[2],
        id,
        f[7],
        f[8],
        issuer,
        display,
        "PRIMARY".equals(f[12]),
        currency,
        unit,
        f[16],
        lot,
        Map.copyOf(routes),
        String.join("|", f));
  }

  /** Public reference facts only. Source locators and rights records stay with operators. */
  record Reference(
      String listing,
      String security,
      String shareClass,
      String company,
      String venue,
      String symbol,
      String issuer,
      String display,
      boolean primary,
      EconomyCurrency currency,
      InstrumentRules.Ratio unit,
      boolean seedUnavailable,
      String evidenceDigest,
      Map<String, String> routes) {}

  List<Reference> references() {
    var result = new ArrayList<Reference>(entries.size());
    for (var entry : entries.values()) {
      var id = entry.id();
      String[] fields = entry.encoded().split("\\|", -1);
      result.add(
          new Reference(
              id.listing(),
              id.security(),
              id.shareClass(),
              id.company(),
              entry.venue(),
              entry.symbol(),
              entry.issuer(),
              entry.display(),
              entry.primary(),
              entry.currency(),
              entry.unit(),
              fields[20].equals("SEED_UNAVAILABLE"),
              fields[26],
              entry.routes()));
    }
    return List.copyOf(result);
  }

  /** Resolve every listing and declared route against the sealed rule version at release time. */
  public void validateRules(RegistryManifest rules) {
    require(rules != null && ruleDigest.equals(rules.digest()), "CATALOG_STALE_RULES");
    var instruments = rules.instruments();
    for (Entry entry : entries.values()) {
      var listing =
          instruments
              .datedListingForCatalog(entry.id().listing(), effectiveMillis)
              .orElseThrow(() -> new IllegalArgumentException("CATALOG_MISSING_LISTING_RULE"));
      require(
          listing.security().equals(entry.id().security())
              && listing.venue().equals(entry.venue())
              && rules.calendar().exchangeIds().contains(entry.venue())
              && listing.currency() == entry.currency()
              && listing.quoteMajorUnits().equals(entry.unit())
              && listing.tickRule().equals(entry.tickRule())
              && listing.lotRule().equals(entry.lot()),
          "CATALOG_LISTING_RULE_MISMATCH");
      for (var peer : entry.routes().entrySet()) {
        var status =
            instruments.lookup(entry.id().listing(), peer.getKey(), effectiveMillis).status();
        boolean matches =
            peer.getValue().equals("ELIGIBLE")
                ? status == InstrumentRules.Status.ELIGIBLE
                : status == InstrumentRules.Status.NONFUNGIBLE
                    || status == InstrumentRules.Status.RESTRICTED;
        require(matches, "CATALOG_ROUTE_MISMATCH");
      }
    }
    // No undeclared executable edge between admitted listings can leak in from the ruleset.
    for (String row : rules.rows()) {
      if (!row.startsWith("REL|")) continue;
      String[] terms = row.split("\\|", -1);
      Entry from = entries.get(terms[1]);
      if (from != null
          && entries.containsKey(terms[2])
          && instruments.lookup(terms[1], terms[2], effectiveMillis).status()
              == InstrumentRules.Status.ELIGIBLE)
        require("ELIGIBLE".equals(from.routes().get(terms[2])), "CATALOG_UNDECLARED_ROUTE");
    }
  }

  /**
   * Launch format v1 permits revisions of facts while retaining the approved permanent identity
   * mapping.
   */
  public void validateSuccessorOf(CatalogManifest prior) {
    for (Entry entry : entries.values()) {
      Entry old = prior.entries.get(entry.id().listing());
      require(
          old != null && entry.id().equals(old.id()) && entry.figi().equals(old.figi()),
          "CATALOG_REASSIGNED_ID");
    }
  }

  private static void associate(Map<String, String> map, String from, String to) {
    String prior = map.putIfAbsent(from, to);
    require(prior == null || prior.equals(to), "CATALOG_ID_CONFLICT");
  }

  private static String hashSet(Set<String> items) {
    return sha256(String.join("\n", new TreeSet<>(items)) + "\n");
  }

  private static String sha256(String value) {
    try {
      return HexFormat.of()
          .formatHex(
              MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    } catch (NoSuchAlgorithmException error) {
      throw new IllegalStateException(error);
    }
  }

  private static String label(String value) {
    byte[] bytes = Base64.getUrlDecoder().decode(value);
    require(
        bytes.length > 0
            && bytes.length <= 512
            && Base64.getUrlEncoder().withoutPadding().encodeToString(bytes).equals(value),
        "CATALOG_LABEL");
    try {
      String decoded =
          StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();
      require(
          !decoded.isBlank()
              && decoded.equals(decoded.strip())
              && decoded.codePoints().noneMatch(Character::isISOControl),
          "CATALOG_LABEL");
      return decoded;
    } catch (CharacterCodingException error) {
      throw new IllegalArgumentException("CATALOG_LABEL_UTF8", error);
    }
  }

  private static String hashField(String value) {
    require(SHA.matcher(value).matches(), "CATALOG_EVIDENCE_HASH");
    return value;
  }

  private static long number(String value, boolean positive) {
    require(NUMBER.matcher(value).matches(), "CATALOG_NUMBER");
    long parsed = Long.parseLong(value);
    require(!positive || parsed > 0, "CATALOG_NUMBER");
    return parsed;
  }

  private static LocalDate date(String value) {
    LocalDate parsed;
    try {
      parsed = LocalDate.parse(value);
    } catch (java.time.DateTimeException error) {
      throw new IllegalArgumentException("CATALOG_DATE", error);
    }
    require(parsed.toString().equals(value), "CATALOG_DATE");
    return parsed;
  }

  private static String key(String value) {
    require(KEY.matcher(value).matches(), "CATALOG_KEY");
    return value;
  }

  private static void dossier(String value, String digest) {
    hashField(digest);
    if (value.equals("sha256:" + digest)) return;
    URI uri = URI.create(value);
    require(
        "https".equals(uri.getScheme()) && uri.getHost() != null && uri.getUserInfo() == null,
        "CATALOG_SOURCE_URL");
  }

  private static void require(boolean condition, String reason) {
    if (!condition) throw new IllegalArgumentException(reason);
  }

  /** Each distinct immutable source and permission artifact is checked once before staging. */
  Set<String> evidenceDigests() {
    var digests = new TreeSet<String>();
    String[] header = rows.getFirst().split("\\|", -1);
    digests.add(header[4]);
    digests.add(header[5]);
    for (String row : rows.subList(1, rows.size())) {
      String[] fields = row.split("\\|", -1);
      digests.add(fields[26]);
      digests.add(fields[28]);
    }
    return Set.copyOf(digests);
  }

  public List<String> rows() {
    return rows;
  }

  public String digest() {
    return digest;
  }

  public String ruleDigest() {
    return ruleDigest;
  }

  public long effectiveMillis() {
    return effectiveMillis;
  }
}
