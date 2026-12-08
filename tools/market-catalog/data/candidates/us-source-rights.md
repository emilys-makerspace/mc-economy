# Source rights for the 200 US candidates

A reviewer can use the following source decisions when preparing a release dossier. Each decision applies to the fields and source identified in that row.

| Fields | Source and permitted extract |
| --- | --- |
| EDGAR issuer name, CIK, ticker, exchange | The four factual fields in the SEC ticker associations can be reused. The SEC describes a periodically updated search aid with no guarantee of complete coverage. Consult separate evidence for admission role, dates and class. [SEC data guide](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) · [SEC reuse guidance](https://www.sec.gov/about/webmaster-frequently-asked-questions) |
| SIC code and short industry label | Use the code and descriptor from each SEC filing header in [US industry evidence](us-industry.csv). Record project-authored mappings separately. [SEC dissemination policy](https://www.sec.gov/privacy.htm) |
| Share class, shares outstanding and date | Extract the factual designation, quantity and observation date from the relevant issuer filing in [US share evidence](us-share-evidence.csv). Preserve the filing URL. Issuers and other third parties may hold rights in authored prose, charts, exhibits or the original arrangement of their material. [SEC reuse guidance](https://www.sec.gov/about/webmaster-frequently-asked-questions) · [Feist decision](https://www.govinfo.gov/content/pkg/USREPORTS-499/pdf/USREPORTS-499-340.pdf) |
| FIGIs and defined FIGI metadata | The identifiers are dedicated to the public domain. The defined associated metadata is offered under MIT terms. Carry the [license notice](FIGI-LICENSE.txt) when shipping substantial covered metadata. Check the scope for each additional field, such as MICs and provider classifications. [OpenFIGI terms](https://www.openfigi.com/docs/terms-of-service) · [FIGI 1.2](https://www.omg.org/spec/FIGI/1.2/PDF) |
| November 13, 2026 regular-session close | Use only the existing per-observation evidence and decision from the [seed review](../b1-seed-evidence.json). Match price type, date, currency, unit and underlying security. Exchange feeds, historical series and newly obtained closes each require their own review. [SEC dissemination policy](https://www.sec.gov/privacy.htm) |

The game labels and internal IDs are project-authored. Keep the source revision, attribution and decision for each shipped field in the release dossier.

## Local personal-use decisions

The project owner confirmed a private, non-commercial use. The [US decisions](personal-source-decisions.csv) pin the sorted set of source URLs for each row. They cover the numerical order constraints stated in the SEC and exchange rules and the primary US venue corroborated by the symbol directory. Store only the operational facts and the source citations. An unavailable price may retain its research URL without carrying a quote or price series. The 25 supplied closes retain their original SEC-based review. These decisions apply to the private game catalog. [Nasdaq symbol directory](https://www.nasdaqtrader.com/Trader.aspx?id=symbollookup) · [Nasdaq copyright notice](https://nasdaqtrader.com/Trader.aspx?id=CopyDisclaimMain)
