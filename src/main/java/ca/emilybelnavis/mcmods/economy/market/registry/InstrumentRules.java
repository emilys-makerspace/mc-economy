package ca.emilybelnavis.mcmods.economy.market.registry;

import ca.emilybelnavis.mcmods.economy.api.EconomyCurrency;
import java.math.BigDecimal;
import java.math.BigInteger;
import java.net.URI;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.NavigableMap;
import java.util.Optional;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Pattern;

/** A generation's detached, read-only listing terms and reviewed directional relationships. */
public final class InstrumentRules {
  public static final int MAX_ROWS = 2048;
  public static final int MAX_BOUNDARIES = 1024;
  private static final int MAX_WEIGHT_BITS = 1024;
  private static final Pattern KEY = Pattern.compile("[a-z][a-z0-9_-]{0,63}");
  private static final Pattern CONTENT_HASH = Pattern.compile("sha256:[0-9a-f]{64}");

  public enum Kind {
    SAME_SECURITY,
    CONVERTIBLE,
    NONFUNGIBLE
  }

  public enum Restriction {
    ELIGIBLE,
    RESTRICTED
  }

  public enum Status {
    UNKNOWN_LISTING,
    UNKNOWN_RELATIONSHIP,
    NONFUNGIBLE,
    RESTRICTED,
    ELIGIBLE
  }

  /** Reduced positive numerator/denominator in the source's declared direction. */
  public record Ratio(long numerator, long denominator) {
    public Ratio {
      if (numerator < 1
          || denominator < 1
          || !big(numerator).gcd(big(denominator)).equals(BigInteger.ONE))
        throw new IllegalArgumentException("INVALID_RATIO");
    }
  }

  /** End is exclusive. Null retains the final representable epoch millisecond. */
  public record Period(long from, Long until) {
    public Period {
      if (until != null && from >= until) throw new IllegalArgumentException("INVALID_INTERVAL");
    }

    boolean contains(long instant) {
      return instant >= from && (until == null || instant < until);
    }
  }

  public record Listing(
      String id,
      String security,
      String venue,
      Period period,
      EconomyCurrency currency,
      Ratio quoteMajorUnits,
      TickSchedule schedule,
      long venueLot,
      long minimumBuy,
      String source)
      implements Dated {
    /** Preserve the fixed-tick constructor used by older integrations. */
    public Listing(
        String id,
        String security,
        String venue,
        Period period,
        EconomyCurrency currency,
        Ratio quoteMajorUnits,
        BigDecimal tick,
        long venueLot,
        String source) {
      this(
          id,
          security,
          venue,
          period,
          currency,
          quoteMajorUnits,
          TickSchedule.parse(tick.toPlainString()),
          venueLot,
          venueLot,
          source);
    }

    /** Base price quantum. Banded prices must also lie on the active band's grid. */
    public BigDecimal tick() {
      return schedule.quantum();
    }

    public String tickRule() {
      return schedule.encoding();
    }

    public String lotRule() {
      return minimumBuy == venueLot ? Long.toString(venueLot) : venueLot + ":" + minimumBuy;
    }

    /** Whole-share buy order admissibility before price and cash settlement validation. */
    public boolean acceptsBuyQuantity(long quantity) {
      return quantity >= minimumBuy && quantity % venueLot == 0;
    }

    /** Least whole-share lot legal at this specific positive integer quantum price. */
    public long settlementStep(long priceTicks) {
      if (priceTicks <= 0) throw new IllegalArgumentException("INVALID_PRICE");
      BigDecimal price = tick().multiply(BigDecimal.valueOf(priceTicks));
      schedule.requireValid(price);
      return stepFor(price);
    }

    private long stepFor(BigDecimal price) {
      BigInteger minorNumerator =
          price
              .unscaledValue()
              .multiply(big(quoteMajorUnits.numerator()))
              .multiply(big(currency.minorUnitsPerMajor()));
      BigInteger denominator =
          BigInteger.TEN.pow(price.scale()).multiply(big(quoteMajorUnits.denominator()));
      return checkedQuantity(
          lcm(big(venueLot), denominator.divide(denominator.gcd(minorNumerator))));
    }
  }

  public record Relationship(
      String fromListing,
      String toListing,
      Period period,
      Kind kind,
      Optional<Ratio> ratio,
      Restriction restriction,
      String source)
      implements Dated {}

  public record LotPair(long input, long output) {}

  public record Route(Status status, Optional<Relationship> relationship) {}

  private record Pair(String from, String to) {}

  private record Edge(String destination, Ratio ratio) {}

  private final Map<String, NavigableMap<Long, Listing>> listings = new HashMap<>();
  private final Map<Pair, NavigableMap<Long, Relationship>> relationships = new HashMap<>();
  private final Set<String> venueIds;

  private InstrumentRules(List<String> rows) {
    if (rows.size() > MAX_ROWS) throw new IllegalArgumentException("INSTRUMENT_ROW_LIMIT");
    Set<String> venues = new HashSet<>();
    TreeSet<Long> boundaries = new TreeSet<>();
    for (String row : rows) {
      if (row == null || row.length() > 4096 || !row.chars().allMatch(c -> c >= 0x21 && c <= 0x7e))
        throw new IllegalArgumentException("INVALID_INSTRUMENT_ROW");
      String[] fields = row.split("\\|", -1);
      Period period;
      if (fields[0].equals("LISTING") && fields.length == 12) {
        period = period(fields[4], fields[5]);
        String[] lot = fields[10].split(":", -1);
        if (lot.length > 2) throw new IllegalArgumentException("INVALID_LOT");
        long increment = positive(lot[0]);
        long minimum = lot.length == 1 ? increment : positive(lot[1]);
        if (minimum < increment
            || minimum % increment != 0
            || (lot.length == 2 && minimum == increment))
          throw new IllegalArgumentException("INVALID_LOT");
        Listing listing =
            new Listing(
                key(fields[1]),
                key(fields[2]),
                key(fields[3]),
                period,
                EconomyCurrency.fromCode(fields[6]),
                ratio(fields[7], fields[8]),
                TickSchedule.parse(fields[9]),
                increment,
                minimum,
                source(fields[11]));
        // The worst-case denominator occurs at one tick. Later multiples may permit smaller fills.
        listing.stepFor(listing.tick());
        var versions = listings.computeIfAbsent(listing.id(), ignored -> new TreeMap<>());
        if (!versions.isEmpty()) {
          Listing original = versions.firstEntry().getValue();
          if (!original.security().equals(listing.security())
              || !original.venue().equals(listing.venue()))
            throw new IllegalArgumentException("LISTING_ID_CONFLICT");
        }
        insert(versions, period, listing);
        venues.add(listing.venue());
      } else if (fields[0].equals("REL") && fields.length == 10) {
        period = period(fields[3], fields[4]);
        Kind kind = Kind.valueOf(fields[5]);
        Restriction restriction = Restriction.valueOf(fields[8]);
        Optional<Ratio> ratio;
        if (kind == Kind.NONFUNGIBLE) {
          if (!fields[6].equals("-")
              || !fields[7].equals("-")
              || restriction != Restriction.RESTRICTED)
            throw new IllegalArgumentException("INVALID_NONFUNGIBLE_TERMS");
          ratio = Optional.empty();
        } else {
          ratio = Optional.of(ratio(fields[6], fields[7]));
        }
        Relationship relation =
            new Relationship(
                key(fields[1]),
                key(fields[2]),
                period,
                kind,
                ratio,
                restriction,
                source(fields[9]));
        if (relation.fromListing().equals(relation.toListing()))
          throw new IllegalArgumentException("SELF_ROUTE");
        var pair = new Pair(relation.fromListing(), relation.toListing());
        insert(relationships.computeIfAbsent(pair, ignored -> new TreeMap<>()), period, relation);
      } else {
        throw new IllegalArgumentException("INVALID_INSTRUMENT_ROW");
      }
      boundaries.add(period.from());
      if (period.until() != null) boundaries.add(period.until());
      if (boundaries.size() > MAX_BOUNDARIES)
        throw new IllegalArgumentException("INSTRUMENT_BOUNDARY_LIMIT");
    }
    for (long boundary : boundaries) validateAt(boundary);
    venueIds = Set.copyOf(venues);
  }

  /** Rows can arrive in any order. Compilation either validates the whole snapshot or throws. */
  public static InstrumentRules compile(List<String> rows) {
    return new InstrumentRules(rows);
  }

  public Set<String> venueIds() {
    return venueIds;
  }

  public Optional<Listing> listing(String id, long instant) {
    return Optional.ofNullable(at(listings.get(key(id)), instant));
  }

  /**
   * Evidence for catalog identity and quoted terms, including a bounded rule outside its window.
   */
  Optional<Listing> datedListingForCatalog(String id, long instant) {
    var versions = listings.get(key(id));
    if (versions == null) return Optional.empty();
    var prior = versions.floorEntry(instant);
    var listing = (prior == null ? versions.firstEntry() : prior).getValue();
    return listing.period().contains(instant) || listing.period().until() != null
        ? Optional.of(listing)
        : Optional.empty();
  }

  /** A missing reverse row never inherits a forward conversion grant. */
  public Route lookup(String fromListing, String toListing, long instant) {
    if (at(listings.get(key(fromListing)), instant) == null
        || at(listings.get(key(toListing)), instant) == null)
      return new Route(Status.UNKNOWN_LISTING, Optional.empty());
    Relationship relation = at(relationships.get(new Pair(fromListing, toListing)), instant);
    if (relation == null) return new Route(Status.UNKNOWN_RELATIONSHIP, Optional.empty());
    Status status = Status.ELIGIBLE;
    if (relation.kind() == Kind.NONFUNGIBLE) status = Status.NONFUNGIBLE;
    else if (relation.restriction() == Restriction.RESTRICTED) status = Status.RESTRICTED;
    return new Route(status, Optional.of(relation));
  }

  /** Minimum exact source and target quantities compatible with both captured price ticks. */
  public LotPair compatibleLots(
      String from, String to, long instant, long fromTicks, long toTicks) {
    Route route = lookup(from, to, instant);
    if (route.status() != Status.ELIGIBLE)
      throw new IllegalArgumentException(route.status().name());
    Ratio ratio = route.relationship().orElseThrow().ratio().orElseThrow();
    long fromLot = listing(from, instant).orElseThrow().settlementStep(fromTicks);
    long toLot = listing(to, instant).orElseThrow().settlementStep(toTicks);
    BigInteger numerator = big(ratio.numerator());
    BigInteger denominator = big(ratio.denominator());
    BigInteger targetMultiple = denominator.multiply(big(toLot));
    BigInteger input = lcm(big(fromLot), targetMultiple.divide(targetMultiple.gcd(numerator)));
    return new LotPair(
        checkedQuantity(input), checkedQuantity(input.multiply(numerator).divide(denominator)));
  }

  private void validateAt(long instant) {
    Map<String, List<Edge>> graph = new HashMap<>();
    for (var versions : relationships.values()) {
      Relationship relation = at(versions, instant);
      if (relation == null) continue;
      Listing from = at(listings.get(relation.fromListing()), instant);
      Listing to = at(listings.get(relation.toListing()), instant);
      if (from == null || to == null)
        throw new IllegalArgumentException("MISSING_EFFECTIVE_LISTING");
      boolean same = from.security().equals(to.security());
      if ((relation.kind() == Kind.SAME_SECURITY) != same)
        throw new IllegalArgumentException("SECURITY_MISMATCH");
      if (relation.kind() == Kind.NONFUNGIBLE) continue;
      Ratio ratio = relation.ratio().orElseThrow();
      if (same) {
        if (ratio.numerator() != ratio.denominator())
          throw new IllegalArgumentException("SAME_SECURITY_RATIO");
        continue;
      }
      // Reciprocal edges are algebraic consistency constraints only, never eligible return routes.
      graph
          .computeIfAbsent(from.security(), ignored -> new ArrayList<>())
          .add(new Edge(to.security(), ratio));
      graph
          .computeIfAbsent(to.security(), ignored -> new ArrayList<>())
          .add(new Edge(from.security(), new Ratio(ratio.denominator(), ratio.numerator())));
    }
    checkCycles(graph);
  }

  private record Weight(BigInteger numerator, BigInteger denominator) {
    Weight multiply(Ratio ratio) {
      BigInteger n = numerator.multiply(big(ratio.numerator()));
      BigInteger d = denominator.multiply(big(ratio.denominator()));
      BigInteger gcd = n.gcd(d);
      n = n.divide(gcd);
      d = d.divide(gcd);
      if (Math.max(n.bitLength(), d.bitLength()) > MAX_WEIGHT_BITS)
        throw new IllegalArgumentException("RATIO_PATH_LIMIT");
      return new Weight(n, d);
    }
  }

  private static void checkCycles(Map<String, List<Edge>> graph) {
    Map<String, Weight> weights = new HashMap<>();
    ArrayDeque<String> queue = new ArrayDeque<>();
    // A stable root makes the finite precision bound independent of manifest row order.
    for (String root : new TreeSet<>(graph.keySet())) {
      if (weights.containsKey(root)) continue;
      weights.put(root, new Weight(BigInteger.ONE, BigInteger.ONE));
      queue.add(root);
      while (!queue.isEmpty()) {
        String current = queue.removeFirst();
        for (Edge edge : graph.get(current)) {
          Weight expected = weights.get(current).multiply(edge.ratio());
          Weight prior = weights.putIfAbsent(edge.destination(), expected);
          if (prior == null) queue.add(edge.destination());
          else if (!prior.equals(expected))
            throw new IllegalArgumentException("CONTRADICTORY_RATIO_CYCLE");
        }
      }
    }
  }

  private interface Dated {
    Period period();
  }

  private static <T extends Dated> void insert(
      NavigableMap<Long, T> versions, Period period, T value) {
    var before = versions.floorEntry(period.from());
    var after = versions.ceilingEntry(period.from());
    if ((before != null && before.getValue().period().contains(period.from()))
        || (after != null && period.contains(after.getKey())))
      throw new IllegalArgumentException("OVERLAPPING_TERMS");
    versions.put(period.from(), value);
  }

  private static <T extends Dated> T at(NavigableMap<Long, T> versions, long instant) {
    if (versions == null) return null;
    var entry = versions.floorEntry(instant);
    return entry != null && entry.getValue().period().contains(instant) ? entry.getValue() : null;
  }

  private static Period period(String from, String until) {
    return new Period(integer(from), until.equals("-") ? null : integer(until));
  }

  private static String key(String value) {
    if (value == null || value.length() > 64 || !KEY.matcher(value).matches())
      throw new IllegalArgumentException("INVALID_ID");
    return value;
  }

  private static String source(String value) {
    if (value.length() > 1024) throw new IllegalArgumentException("INVALID_SOURCE");
    if (CONTENT_HASH.matcher(value).matches()) return value;
    URI uri = URI.create(value);
    if (!"https".equals(uri.getScheme()) || uri.getHost() == null || uri.getUserInfo() != null)
      throw new IllegalArgumentException("INVALID_SOURCE");
    return value;
  }

  private static long integer(String value) {
    long number = Long.parseLong(value);
    if (!Long.toString(number).equals(value))
      throw new IllegalArgumentException("NONCANONICAL_INTEGER");
    return number;
  }

  private static long positive(String value) {
    long number = integer(value);
    if (number < 1) throw new IllegalArgumentException("NONPOSITIVE_QUANTITY");
    return number;
  }

  private static Ratio ratio(String numerator, String denominator) {
    return new Ratio(positive(numerator), positive(denominator));
  }

  private static BigInteger big(long value) {
    return BigInteger.valueOf(value);
  }

  private static BigInteger lcm(BigInteger a, BigInteger b) {
    return a.divide(a.gcd(b)).multiply(b);
  }

  private static long checkedQuantity(BigInteger value) {
    try {
      return value.longValueExact();
    } catch (ArithmeticException e) {
      throw new IllegalArgumentException("QUANTITY_OVERFLOW", e);
    }
  }
}
