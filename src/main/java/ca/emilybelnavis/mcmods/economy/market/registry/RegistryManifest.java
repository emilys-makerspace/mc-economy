package ca.emilybelnavis.mcmods.economy.market.registry;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;

/** Immutable, validated B1 rule input. Its digest covers the data format and every source row. */
public final class RegistryManifest {
  public static final int MAX_ROWS = 1024;
  public static final int MAX_BYTES = 1_048_576;
  public static final int MAX_ROW_BYTES = 4096;

  private final List<String> rows;
  private final String digest;
  private final VenueCalendar calendar;
  private final InstrumentRules instruments;

  private RegistryManifest(List<String> rows, VenueCalendar calendar, InstrumentRules instruments) {
    this.rows = rows;
    this.calendar = calendar;
    this.instruments = instruments;
    this.digest = contentDigest(rows);
  }

  public static RegistryManifest compile(List<String> input) {
    if (input.isEmpty() || input.size() > MAX_ROWS)
      throw new IllegalArgumentException("RULE_COUNT_LIMIT");
    var rows = new ArrayList<String>(input.size());
    var calendarRows = new ArrayList<String>();
    var instrumentRows = new ArrayList<String>();
    var distinct = new HashSet<String>();
    int size = 0;
    for (String row : input) {
      if (row == null
          || row.isEmpty()
          || row.length() > MAX_ROW_BYTES
          || !row.chars().allMatch(c -> c >= 32 && c <= 126))
        throw new IllegalArgumentException("INVALID_RULE_ROW");
      size += row.length();
      if (size > MAX_BYTES) throw new IllegalArgumentException("MANIFEST_SIZE_LIMIT");
      if (!distinct.add(row)) throw new IllegalArgumentException("DUPLICATE_RULE_ROW");
      if (row.startsWith("CAL|")) calendarRows.add(row);
      else if (row.startsWith("LISTING|") || row.startsWith("REL|")) instrumentRows.add(row);
      else throw new IllegalArgumentException("UNKNOWN_RULE_TYPE");
      rows.add(row);
    }
    var calendar = VenueCalendar.compile(calendarRows);
    var instruments = InstrumentRules.compile(instrumentRows);
    if (!calendar.exchangeIds().containsAll(instruments.venueIds()))
      throw new IllegalArgumentException("UNKNOWN_LISTING_VENUE");
    rows.sort(String::compareTo);
    return new RegistryManifest(List.copyOf(rows), calendar, instruments);
  }

  private static String contentDigest(List<String> rows) {
    // Printable ASCII strings only. JCS requires escaping double quotes and backslashes.
    var json = new StringBuilder("{\"format\":\"b1-rules-v1\",\"rows\":[");
    for (int i = 0; i < rows.size(); i++) {
      if (i > 0) json.append(',');
      json.append('"').append(rows.get(i).replace("\\", "\\\\").replace("\"", "\\\"")).append('"');
    }
    json.append("]}");
    try {
      var hash = MessageDigest.getInstance("SHA-256");
      return HexFormat.of()
          .formatHex(hash.digest(json.toString().getBytes(StandardCharsets.UTF_8)));
    } catch (NoSuchAlgorithmException e) {
      throw new IllegalStateException(e);
    }
  }

  public List<String> rows() {
    return rows;
  }

  public String digest() {
    return digest;
  }

  public VenueCalendar calendar() {
    return calendar;
  }

  public InstrumentRules instruments() {
    return instruments;
  }
}
