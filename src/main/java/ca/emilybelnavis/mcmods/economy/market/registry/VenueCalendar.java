package ca.emilybelnavis.mcmods.economy.market.registry;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.DateTimeException;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.time.zone.ZoneOffsetTransition;
import java.time.zone.ZoneRules;
import java.time.zone.ZoneRulesProvider;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/**
 * Reviewed continuous-session rules. The manifest contains the offsets used for historical reads.
 */
public final class VenueCalendar {
  public enum Status {
    OPEN,
    CLOSED,
    CALENDAR_UNAVAILABLE
  }

  public record Interval(long openMillis, long closeMillis) {}

  public record Session(
      Status status,
      String exchangeId,
      String mic,
      String zone,
      String source,
      String tzdbVersion,
      LocalDate tradingDate,
      List<Interval> intervals) {
    public Session {
      intervals = List.copyOf(intervals);
    }
  }

  private record LocalSpan(LocalTime from, LocalTime until, boolean uncertain) {}

  private record Schedule(boolean available, List<LocalSpan> spans) {
    static final Schedule CLOSED = new Schedule(true, List.of());
    static final Schedule UNKNOWN = new Schedule(false, List.of());
  }

  private record YearRule(
      String id,
      String mic,
      String zone,
      String source,
      String tzdb,
      int year,
      ZoneRules offsets,
      Schedule normal,
      Map<LocalDate, Schedule> overrides,
      long fromMillis,
      long untilMillis) {
    Session lookup(long millis) {
      var instant = Instant.ofEpochMilli(millis);
      var date = LocalDateTime.ofInstant(instant, offsets.getOffset(instant)).toLocalDate();
      var day =
          overrides.getOrDefault(
              date, date.getDayOfWeek().getValue() >= 6 ? Schedule.CLOSED : normal);
      var intervals = new ArrayList<Interval>();
      Status status = day.available ? Status.CLOSED : Status.CALENDAR_UNAVAILABLE;
      for (var span : day.spans) {
        var from = date.atTime(span.from);
        var until = date.atTime(span.until);
        var starts = offsets.getValidOffsets(from);
        var ends = offsets.getValidOffsets(until);
        if (starts.size() != 1 || ends.size() != 1)
          return new Session(
              Status.CALENDAR_UNAVAILABLE, id, mic, zone, source, tzdb, date, List.of());
        long open = from.toInstant(starts.getFirst()).toEpochMilli();
        long close = until.toInstant(ends.getFirst()).toEpochMilli();
        if (!span.uncertain) intervals.add(new Interval(open, close));
        if (millis >= open && millis < close)
          status = span.uncertain ? Status.CALENDAR_UNAVAILABLE : Status.OPEN;
      }
      return new Session(status, id, mic, zone, source, tzdb, date, intervals);
    }
  }

  private final Map<String, Map<Integer, YearRule>> years;

  private VenueCalendar(Map<String, Map<Integer, YearRule>> years) {
    this.years = Map.copyOf(years);
  }

  public static List<String> bundledRows() {
    var input = VenueCalendar.class.getResourceAsStream("/data/economy/market/venue-calendars.txt");
    if (input == null) throw new IllegalStateException("Missing bundled venue calendar");
    try (var reader = new BufferedReader(new InputStreamReader(input, StandardCharsets.US_ASCII))) {
      return reader.lines().toList();
    } catch (IOException e) {
      throw new IllegalStateException("Cannot read bundled venue calendar", e);
    }
  }

  public static VenueCalendar compile(List<String> rows) {
    if (rows.size() > 512) throw invalid();
    Map<String, Map<Integer, YearRule>> years = new HashMap<>();
    Map<String, String> micYears = new HashMap<>();
    for (String row : rows) {
      YearRule rule;
      try {
        rule = parse(row);
      } catch (DateTimeException | NumberFormatException | ArithmeticException e) {
        throw new IllegalArgumentException("INVALID_CALENDAR", e);
      }
      var venueYears = years.computeIfAbsent(rule.id, ignored -> new TreeMap<>());
      if (venueYears.putIfAbsent(rule.year, rule) != null
          || micYears.putIfAbsent(rule.mic + "/" + rule.year, rule.id) != null) throw invalid();
    }
    years.replaceAll(
        (id, venueYears) -> {
          YearRule prior = null;
          for (YearRule rule : venueYears.values()) {
            if (prior != null && prior.untilMillis > rule.fromMillis) throw invalid();
            prior = rule;
          }
          return Map.copyOf(venueYears);
        });
    return new VenueCalendar(years);
  }

  public Set<String> exchangeIds() {
    return years.keySet();
  }

  public Session lookup(String exchangeId, long utcMillis) {
    var venueYears = exchangeId == null ? null : years.get(exchangeId);
    if (venueYears != null) {
      int utcYear = Instant.ofEpochMilli(utcMillis).atOffset(ZoneOffset.UTC).getYear();
      for (int year = utcYear - 1; year <= utcYear + 1; year++) {
        var rule = venueYears.get(year);
        if (rule != null && utcMillis >= rule.fromMillis && utcMillis < rule.untilMillis)
          return rule.lookup(utcMillis);
      }
    }
    return new Session(
        Status.CALENDAR_UNAVAILABLE, exchangeId, null, null, null, null, null, List.of());
  }

  private static YearRule parse(String row) {
    if (row == null || row.length() > 4096 || !row.chars().allMatch(c -> c >= 33 && c <= 126))
      throw invalid();
    var f = row.split("\\|", -1);
    if (f.length != 11
        || !f[0].equals("CAL")
        || !f[1].matches("[a-z][a-z0-9_-]{0,63}")
        || !f[2].matches("[A-Z0-9]{4}")
        || !f[3].matches("[A-Za-z_]+(/[A-Za-z_+-]+)+")
        || !f[4].matches("[a-z][a-z0-9_-]{0,63}")
        || !f[5].matches("[0-9]{4}[a-z]+")
        || !f[6].matches("[1-9][0-9]{3}")) throw invalid();
    ZoneId.of(f[3]); // Validate IANA identity; historical conversion uses retained offsets below.
    int year = Integer.parseInt(f[6]);
    var zone = retainedOffsets(year, f[7], f[8]);
    var overrides = new HashMap<LocalDate, Schedule>();
    LocalDate previous = null;
    if (!f[10].equals("-")) {
      for (var exception : f[10].split(";", -1)) {
        var pair = exception.split("=", -1);
        if (pair.length != 2) throw invalid();
        var date = LocalDate.parse(pair[0]);
        if (date.getYear() != year || (previous != null && !previous.isBefore(date)))
          throw invalid();
        overrides.put(date, schedule(pair[1]));
        previous = date;
      }
    }
    long from = midnight(year, zone);
    long until = midnight(year + 1, zone);
    var declared = ZoneRulesProvider.getVersions(f[3]).get(f[5]);
    if (declared != null) verifyOffsets(zone, declared, from, until);
    return new YearRule(
        f[1],
        f[2],
        f[3],
        f[4],
        f[5],
        year,
        zone,
        schedule(f[9]),
        Map.copyOf(overrides),
        from,
        until);
  }

  /**
   * An installed matching edition provides an independent check. Otherwise the reviewed transition
   * table is authoritative so a later tzdb upgrade cannot alter existing history.
   */
  private static void verifyOffsets(ZoneRules retained, ZoneRules declared, long from, long until) {
    var at = Instant.ofEpochMilli(from);
    var end = Instant.ofEpochMilli(until);
    if (!retained.getOffset(at).equals(declared.getOffset(at))) throw invalid();
    while (true) {
      var expected = declared.nextTransition(at);
      var found = retained.nextTransition(at);
      if (expected == null || !expected.getInstant().isBefore(end)) {
        if (found != null && found.getInstant().isBefore(end)) throw invalid();
        return;
      }
      if (!expected.equals(found)) throw invalid();
      at = expected.getInstant();
    }
  }

  private static long midnight(int year, ZoneRules zone) {
    var local = LocalDate.of(year, 1, 1).atStartOfDay();
    var offsets = zone.getValidOffsets(local);
    if (offsets.size() != 1) throw invalid();
    return local.toInstant(offsets.getFirst()).toEpochMilli();
  }

  private static ZoneRules retainedOffsets(int year, String initial, String encoded) {
    ZoneOffset base = ZoneOffset.ofTotalSeconds(Math.toIntExact(number(initial)));
    var transitions = new ArrayList<ZoneOffsetTransition>();
    var before = base;
    long last = Long.MIN_VALUE;
    if (!encoded.equals("-")) {
      for (String field : encoded.split(",", -1)) {
        var parts = field.split(":", -1);
        if (parts.length != 2 || transitions.size() >= 8) throw invalid();
        long epoch = number(parts[0]);
        var after = ZoneOffset.ofTotalSeconds(Math.toIntExact(number(parts[1])));
        var local = LocalDateTime.ofEpochSecond(epoch, 0, before);
        if (epoch <= last || local.getYear() != year || before.equals(after)) throw invalid();
        transitions.add(ZoneOffsetTransition.of(local, before, after));
        before = after;
        last = epoch;
      }
    }
    return ZoneRules.of(base, base, List.of(), transitions, List.of());
  }

  private static long number(String s) {
    long value = Long.parseLong(s);
    if (!Long.toString(value).equals(s)) throw invalid();
    return value;
  }

  private static Schedule schedule(String text) {
    if (text.equals("?")) return Schedule.UNKNOWN;
    if (text.equals("C")) return Schedule.CLOSED;
    var spans = new ArrayList<LocalSpan>();
    LocalTime last = null;
    for (var item : text.split(",", -1)) {
      boolean uncertain = item.startsWith("?");
      if (uncertain) item = item.substring(1);
      if (spans.size() >= 8
          || !item.matches("[0-9]{2}:[0-9]{2}(:[0-9]{2})?-[0-9]{2}:[0-9]{2}(:[0-9]{2})?"))
        throw invalid();
      var pair = item.split("-");
      var from = LocalTime.parse(pair[0]);
      var until = LocalTime.parse(pair[1]);
      if (!from.toString().equals(pair[0])
          || !until.toString().equals(pair[1])
          || !from.isBefore(until)
          || (last != null && last.isAfter(from))) throw invalid();
      spans.add(new LocalSpan(from, until, uncertain));
      last = until;
    }
    return new Schedule(true, List.copyOf(spans));
  }

  private static IllegalArgumentException invalid() {
    return new IllegalArgumentException("INVALID_CALENDAR");
  }
}
