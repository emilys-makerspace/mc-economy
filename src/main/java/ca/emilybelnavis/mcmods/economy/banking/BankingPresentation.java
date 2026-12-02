package ca.emilybelnavis.mcmods.economy.banking;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** Removes internal identifiers and protocol details before normal GUI snapshots reach clients. */
final class BankingPresentation {
  private static final Pattern UUID =
      Pattern.compile(
          "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}");
  private static final Pattern IDENTIFIER_LINE =
      Pattern.compile(
          "(?i)(?:account(?: id| uuid)?|transaction(?: id)?|receipt id|operation id)\\s*:\\s*"
              + UUID.pattern());
  private static final Pattern NUMBERED_LINE = Pattern.compile("[1-8]\\. .*");
  private static final Pattern CODE = Pattern.compile("[A-Z][A-Z0-9_]{2,}");

  private BankingPresentation() {}

  static List<String> lines(BankingMenu.Access access, String page, List<String> source) {
    // Consent reviews contain the exact provider and external key the founder is authorizing.
    // The integration creation receipt contains the company ID that founder needs to share.
    if (access == BankingMenu.Access.CORPORATION
        && (page.equals("office_integrations") || page.equals("office_creation_receipt")))
      return List.copyOf(source);
    return lines(source);
  }

  static List<String> lines(List<String> source) {
    var result = new ArrayList<String>();
    boolean hideOutcomeCode = false;
    for (String line : source) {
      if (line == null) continue;
      String english = UiText.render(line, "en_gb");
      if ((english.startsWith("Operation ") || english.startsWith("Original operation:"))
          && UUID.matcher(english).find()) {
        hideOutcomeCode = true;
        continue;
      }
      if (hideOutcomeCode
          && (CODE.matcher(english).matches() || english.matches("[a-z0-9 ]{3,}"))) {
        hideOutcomeCode = false;
        continue;
      }
      hideOutcomeCode = false;
      if (english.startsWith("Transaction ")
          && UUID.matcher(english.substring("Transaction ".length())).matches()) continue;
      if (english.startsWith("Terminal revision ")
          || UUID.matcher(english).matches()
          || IDENTIFIER_LINE.matcher(english.strip()).matches()) continue;
      String clean = line;
      if (english.startsWith("History for "))
        clean = UiText.mapText(clean, text -> UUID.matcher(text).replaceFirst("").stripTrailing());
      if (english.matches("#[0-9]+ .+"))
        clean = UiText.mapText(clean, text -> text.replaceFirst("^#[0-9]+ ", ""));
      if (english.indexOf(" — ", 3) >= 0
          && NUMBERED_LINE.matcher(english).matches()
          && UUID.matcher(english).find()) {
        String number = english.substring(0, english.indexOf('.') + 1);
        String kind = english.substring(english.lastIndexOf('—') + 1).strip();
        clean =
            number
                + " "
                + switch (kind) {
                  case "register-goods-v1" -> UiText.t("ui.bank.register_purchase");
                  case "withdrawal-cash-v1" -> UiText.t("ui.bank.cash_withdrawal");
                  case "deposit-original-v1" -> UiText.t("ui.bank.deposit_return");
                  default -> UiText.t("ui.bank.protected_items");
                };
      }
      clean =
          UiText.mapText(
              clean,
              text ->
                  UUID.matcher(text)
                      .replaceAll(
                          java.util.regex.Matcher.quoteReplacement(
                              UiText.t("ui.bank.redacted_account"))));
      if (!clean.isBlank()) result.add(clean);
    }
    return List.copyOf(result);
  }

  static String status(String source) {
    if (source == null || source.isBlank()) return UiText.t("ui.bank.ready");
    String english = UiText.render(source, "en_gb");
    if (english.contains("retry preserves operation")) return UiText.t("ui.bank.retry_outcome");
    if (UUID.matcher(english).find()) return UiText.t("ui.bank.debug_details");
    if (CODE.matcher(english).matches()) {
      return UiText.t("ui.bank.request_processed");
    }
    return source;
  }
}
