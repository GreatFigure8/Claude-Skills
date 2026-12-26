# Lessons from past projects: receivables and customers

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** good on customers and source data. No AutoInvoice run, AutoInvoice rejection or receipt import was seen, so there is no
AutoInvoice error text here.

## Transactions

1. Dynamics AX 2012 open AR: "open" is a row in `CUSTTRANSOPEN`, not a header balance. Join `CUSTTRANSOPEN.REFRECID = CUSTTRANS.RECID` (same `DATAAREAID`), then `CUSTINVOICEJOUR` on invoice id + voucher + date + account, then `CUSTINVOICETRANS`; check open rows = distinct invoices = headers found before building lines. [confirmed]

2. Partially settled invoices: source invoice lines carry the original amounts, so a line-level AutoInvoice file overstates open AR by the settled portion. Decide original amount (plus receipts) versus remaining balance before mapping, and reconcile the file total to the subledger open balance, not to its own line sum. [confirmed]

3. AX invoices entered directly in AR (no sales order) store `LINENUM` = 0 on every line, so the legacy line number is not unique and exports as `0E-16`. Generate the sequence with `ROW_NUMBER() OVER (PARTITION BY company, invoice ORDER BY LINENUM, RECID)`, cast it to an integer, and use that in the line transactions flexfield segment. [confirmed]

4. AX virtual companies: the customer master can sit under one `DATAAREAID` while invoices and open items sit under another, so filtering both by the same company returns zero invoices or zero customers. Find the operating company first, then prove the account-number overlap is 100% before relying on the join. [confirmed]

5. Unapplied receipts and prepayments sit in the same AX open-items table as invoices but have no invoice number (type 15 rows in the source seen, type 8 for invoices). They cannot go through AutoInvoice as they are; split them out and agree a receipt or on-account route, otherwise the converted balance will not tie. The type meanings were inferred, so get the AR owner to confirm them. [confirmed for the data, reported for the type meanings]

6. AX credit memos are not a separate transaction type: they are invoice-type rows with a negative amount. Split on the sign of the invoice total to assign a Credit Memo transaction type; negative lines also occur inside positive invoices, so do not split on line sign. [confirmed]

7. Do not select conversion customers or items by "net balance <> 0". Many customers net to zero because open invoices, credit memos and receipts offset each other, and every one of those items is still open. [confirmed]

8. Legacy invoice numbers can be unique in the open set yet duplicated across full history. Test uniqueness on the exact population being loaded, and define a composite or suffixed `TRX_NUMBER` rule if history is in scope. [confirmed]

9. Deriving `RA_INTERFACE_DISTRIBUTIONS_ALL` from legacy GL fails when several invoices share one voucher: the postings cannot be attributed to a single invoice. Keep only invoices whose debits and credits each equal the invoice amount, and route the rest to a separate approach. [confirmed]

10. Mapping every legacy debit to `REC` and every credit to `REV` is only a guess; some credits on real invoices were deposit or liability accounts. Have Finance confirm the account class per posting type before loading distributions. [reported]

11. A chart-of-accounts crosswalk can return a segment value that does not exist in the target environment. Validate each mapped value against that environment's own value sets (not the one the crosswalk was built for), and if one posting fails, hold back the whole invoice rather than the single distribution. [confirmed]

12. If a Standard Memo Line drives the accounting, leave `RA_INTERFACE_DISTRIBUTIONS_ALL` empty and let AutoAccounting derive the accounts. First check the memo line has a revenue account for that business unit or that AutoAccounting supplies one; project-defined conversion memo lines were found with no account at all. [reported]

13. `Memo Line Name`, `Transaction Batch Source Name` and `Transaction Type Name` are matched to setup by name, so copy them from the target, never from a design document. A one-word typo in the memo line name travelled from a request into the generated file and the functional design. [reported]

14. The AutoInvoice template has both `Business Unit Identifier` and `*Business Unit Name`. When one comes from a design document and the other from a mapping file they can point at different business units, or the same id can end up paired with two names. Look both up together from `FUN_ALL_BUSINESS_UNITS_V`. [reported]

15. Legal-entity to business-unit lookups that compare names are case sensitive: a source name in capitals matched nothing and `*Business Unit Name` came out blank with no error. Normalize case on both sides, or key on the entity code, and test for blanks after the fill. [confirmed]

16. The bill-to source system and reference on invoice lines must be the same pair used in the customer load. Labels drift between streams (customers loaded under one source-system code, invoices built with another), which leaves bill-tos unresolvable; agree one code and reuse it in both files. [reported]

17. Lines and distributions link only through identical `INTERFACE_LINE_CONTEXT` plus `INTERFACE_LINE_ATTRIBUTE1-15` on both sheets. Build the keys once in a shared query (for example entity, invoice id, voucher, line sequence) and check for orphans in both directions. [reported]

18. Profile legacy text before mapping `*Transaction Line Description` and `Transaction Number`: a real open-AR set had blank descriptions (a required column), descriptions over 240 characters, and invoice numbers over 20 characters with embedded spaces. Default the blanks and check target lengths instead of truncating silently. [confirmed for the data, reported for the limits]

19. AX value traps: `1900-01-01` means null date, `EXCHRATE` is stored times 100, and decimals carry 16 places. Null the date, divide the rate by 100, cast amounts to 2 decimals and prices to 4, and keep account and invoice numbers as text so leading zeros survive. [confirmed]

20. Dynamics GP open AR: `RM20101` holds only document headers (`CURTRXAM` is the open amount, `RMDTYPAL` the document type). Real invoice lines are in `SOP30300`, so check there before inventing a one-line or split invoice. Also range-check dates, as year typos survive in GP. [confirmed]

21. Do not infer invoice currency from the business unit name. A unit whose name said EUR had source invoices almost entirely in GBP; profile the currency on the invoices and get the mismatch resolved before filling `*Currency Code`. [confirmed]

22. Post-load check: transactions left at `COMPLETE_FLAG = 'N'` in `RA_CUSTOMER_TRX_ALL` have no payment schedule, so they drop out of any balance taken from `AR_PAYMENT_SCHEDULES_ALL`. Count incomplete transactions separately when reconciling a conversion. [reported]

23. Reporting amounts from `RA_CUSTOMER_TRX_LINES_ALL`: filter `LINE_TYPE` explicitly. Tax is stored as separate `TAX` lines and chargebacks as `CB`, so an unfiltered `SUM(EXTENDED_AMOUNT)` mixes tax into sales; credit memos arrive as negatives. [confirmed]

24. `HZ_CUST_SITE_USES_ALL.LOCATION` is not unique across business units; the same site code was found in two. Include `ORG_ID` from the transaction in any key built from the bill-to location. [confirmed]

25. Fusion AR setup tables do not follow the EBS org model. on the pod queried, `RA_BATCH_SOURCES_ALL` had no `BATCH_SOURCE_ID` or `ORG_ID` column (Oracle's docs do list `BATCH_SOURCE_ID`; `BATCH_SOURCE_SEQ_ID` is the key), `AR_MEMO_LINES_ALL_B` has no `ORG_ID`, and transaction types are held per reference data set with a null `ORG_ID`. Check the data dictionary, and resolve setup through the business unit's reference data set. [confirmed]

## Customers

1. Customer import is a chain, not one job: upload the zip to UCM account `fin$/receivables$/import$`, run `InterfaceLoaderController` with selector 4 ("Import Trading Community Data in Bulk") and the document id, then run `CDMAutoBulkImportJob`. If the loader step is skipped the bulk job finds nothing to load. [confirmed for the chain, reported for the skipped-step result]

2. Run `CDMAutoBulkImportJob` in preview first (argument 14 = Y), then commit with N. The job creates the batch itself, so do not pre-create it. The same batch id was committed in place after a preview; a wrapper tool may instead insist on a new id for the commit. Set the flag to Y explicitly: its default is `#NULL`, and a blank may not behave as preview. [confirmed, blank behaviour reported]

3. A clean preview does not prove the customer profiles. Preview validates party, location, site, account and site use only, so check `RA_CUSTOMER_PROFILES_INT_ALL` values against setup yourself and count current profiles after the commit. [reported]

4. CSVs built outside Oracle's template macro must match the loader's layout, not the sheet's: no header row, exact file names (for example `HzImpPartiesT.csv`), UTF-8 without BOM, a trailing `END` column. The profile file order differs from the sheet (`Organization ID` is 82nd on the sheet but 78th in Oracle's control file; `fusion.py fbdi` prints the file order). Writing sheet order can load "successfully" with values in the wrong columns. [reported]

5. Oracle's Customer Import workbook ships with 10 to 30 rows on sheets you may never touch (contacts, contact points, banks, pay methods, relationships), and they are packaged with your data. Start from a copy with everything below row 4 deleted, and check the package contains only the sheets you filled. [confirmed]

6. `BATCH_ID` on the `HZ_IMP_*` sheets is numeric: values such as `YYYYMMDD_01` are invalid. Use digits only (for example YYYYMMDD plus a two-digit sequence), the same on every sheet, and check it is unused in `HZ_IMP_BATCH_SUMMARY`. [reported]

7. Upload tooling may restamp the batch id, so the id in the staged file may not exist in Fusion. Record the final id, and tie rows back through `REQUEST_ID` and `CREATED_BY_MODULE` (`ORA_HZ_DATA_IMPORT` for parties, accounts, sites, locations and contact points; `PROFILE_IMPORT` for profiles). [confirmed]

8. Customer accounts, account sites and site uses carry no business unit: `HZ_CUST_ACCOUNTS`, `HZ_CUST_ACCT_SITES_ALL` and `HZ_CUST_SITE_USES_ALL` have no `ORG_ID`; sites use `SET_ID`. Count "customers by BU" from the source-system reference or load stream, not from a BU column. The import's profile sheet still requires `Organization ID`. [confirmed]

9. Leaving payment terms blank to inherit them works only if the profile class has terms. The `DEFAULT` class had none, so accounts would have loaded without terms. Query the class first, then name a class with standard terms or send the term. [confirmed]

10. Reuse the exact source system and reference style of earlier loads. If existing accounts are keyed on the bare legacy account number, a new prefixed style loads cleanly but a later reload creates duplicates instead of updates. Read `HZ_ORIG_SYS_REFERENCES` before choosing, and add suffixes only for sites, locations and uses. [reported]

11. The source system code must be registered and active in each target environment. A code active in one was missing in another, so make this a pre-load check per environment rather than assuming the setup was migrated. [confirmed]

12. Check for existing customers on normalized names (strip Ltd/Limited, Inc and punctuation) as well as on account number. A name-prefix check misses suffix variants, and a party can already exist with no account; then add the account to that party instead of creating a second party. [confirmed for party-without-account, reported for the rest]

13. AX 2012 addresses are date-effective: `LOGISTICSPOSTALADDRESS` keeps superseded versions. Filter to the current row (`VALIDTO` >= 2154-12-31), expect some customers with no current address, and convert `COUNTRYREGIONID` from ISO-3 to the ISO-2 code Fusion needs. [confirmed]

14. Some AX parties own more than one customer account, so joining `CUSTTABLE` directly to `DIRPARTYLOCATION` duplicates their addresses and repeats the location reference. Build parties and locations at `PARTYNUMBER` grain and accounts at `ACCOUNTNUM` grain. [confirmed]

15. When several legacy customers are merged into one party, each legacy address may be flagged primary. Fusion expects exactly one `IDENTIFYING_ADDRESS_FLAG` = Y per party, so apply an explicit tie-break and set the rest to N. [reported]

16. Merge rules need a persisted crosswalk from every merged legacy account to its survivor before invoices load, or open items on merged accounts have no bill-to. Load survivors even if they are inactive, and use the same crosswalk in the invoice and balance streams. [reported]

17. Tax-id matching finds duplicates that names miss, but clean the field first: a literal `-` was used as "none" on thousands of rows and would group unrelated customers. Conversely, repeated generic names (schools, public bodies) can be genuinely different customers, so do not merge on name alone. [confirmed]

18. AX may store every customer as an organization, individuals included, so the party type cannot separate them. Agree a rule for likely individuals before fixing `PARTY_TYPE` = ORGANIZATION, because persons use different name columns in the import. [confirmed]

19. Every child sheet must use the same selected population. Sampling or filtering each `HZ_IMP_*` sheet independently leaves sites and accounts whose parents are not in the file; fix one master list of parties and accounts and drive every sheet from it. [reported]

20. Contacts are person parties. `HZ_IMP_PARTIES_T` rows equal customers plus contact persons, so its count will not match customer accounts; reconcile organizations and persons separately. Email or phone without a person name can load as party-level rows in `HZ_IMP_CONTACTPTS_T` without the contact sheets. [confirmed for the counts, reported for party-level contact points]

21. Extraction tools can mask or synthesize names, emails and collector values without failing, and the import accepts them. Check sample values against the source before loading; row counts reconcile perfectly while every email is fake. [confirmed]

22. Before loading invoices, run a customer gap query: accounts with no site, no active `BILL_TO` site use, more than one primary `BILL_TO`, or no current account-level row in `HZ_CUSTOMER_PROFILES_F` (`SITE_USE_ID IS NULL`, `SYSDATE` between the effective dates). A clean customer import still left accounts without an active bill-to. [confirmed]

23. Reconcile by entity with both `COUNT(*)` and `COUNT(DISTINCT key)` per load stream, for parties, accounts, sites, uses, locations, contacts, contact points and current profiles. If the stream is derived from site country, accounts without a site fall into "unassigned", so show that bucket. [confirmed]

24. Column traps for customer SQL: `HZ_PARTIES` had no `KNOWN_AS` or `ORGANIZATION_NAME_PHONETIC`; the party tax id is `JGZZ_FISCAL_CODE`, while `TAX_REFERENCE` sits on `HZ_CUST_SITE_USES_ALL`. The tested contact join went `HZ_CUST_ACCOUNT_ROLES` to `HZ_RELATIONSHIPS` with `DIRECTIONAL_FLAG = 'F'`, then `SUBJECT_ID` to the person party, and did not fan out. [confirmed]

25. Check how the country's geography maps to address columns before mapping addresses. `HZ_GEO_STRUCT_MAP_DTL` gives the column per level, and a level can map to one (such as `ADDR_ELEMENT_ATTRIBUTE3`) that no address format displays, so only a load can fill it. Also look for the same region loaded twice, with and without diacritics, in `HZ_GEOGRAPHIES`. [confirmed]
