# Lessons from past projects: items and inventory

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** good on items, thin on stock and cost. Nobody loaded or queried on-hand balances, transactions, lots, serials or costs, so
that section holds adjacent findings only.

## Items

### Reading import results

1. When reporting Item Import results, join `EGP_SYSTEM_ITEMS_INTERFACE` to `EGP_IMPORT_ERRORS` on `TRANSACTION_ID` plus `REQUEST_ID`. Joining only on `REQUEST_ID`/`LOAD_REQUEST_ID` pairs every item with every message in the run, so a few hundred items become hundreds of thousands of rows, real errors appear against successful items, and large loads time out. [confirmed]

2. Do not join or filter `EGP_IMPORT_ERRORS` on `LOAD_REQUEST_ID`: in some runs it is null on every error row, so the report shows failed items with blank messages, or no errors at all. Filter the interface table by load request and the error table by `REQUEST_ID`. [confirmed]

3. A row in `EGP_IMPORT_ERRORS` is not necessarily an error. It also holds trace lines (`ERROR_COLUMN_NAME = 'IMPORT_GATHER_STATS_DETAILS'`, severity D) and "...was created successfully" messages, so keep severity E (or exclude those two patterns) and take item status from `CONFIRM_STATUS`. [confirmed]

4. `CONFIRM_STATUS` has at least three values: `SUC`, `ERR` and `PAR`. A `DECODE` that maps only ERR and SUC shows blanks for `PAR`, which appeared on rows where the item was processed but a child row such as its category assignment failed. [confirmed that PAR occurs with category errors; "partial" as its meaning is reported]

5. In `EGP_SYSTEM_ITEMS_INTERFACE`, read `PROCESS_STATUS` 3 as error and 7 as success; rows still at 0 were not processed. Confirm the decode in your release, because it was inferred from which rows carried errors. [reported]

6. An Item Import that succeeds in seconds with nothing loaded has often been submitted with a Batch ID that no interface row carries. Check the submitted parameters in `ESS_REQUEST_PROPERTY` and compare them with `BATCH_ID` on the interface rows before looking for data errors. [confirmed for the zero-record run and batch with no rows]

7. When items are missing after a load, sort them into three groups: loaded, rejected (interface rows with errors) and never submitted (no interface row at all). In one reconciliation almost half of the missing items had never reached the interface, so fixing setup errors alone would not have recovered them. [confirmed]

8. "The specified item does not exist." (`EGP_ITEM_NOT_EXIST`) is usually a follow-on error: the create failed on UOM, template or item class, and the update, category or association row for the same item then has nothing to attach to. Fix the create error first and do not count these rows as separate failures. [reported; the pattern repeats across several loads]

### Sequence, transaction type and org assignment

9. Load items first and confirm they exist in the master org before sending `EGO_ITEM_ASSOCIATIONS_INTF`. Associations sent for items that cannot be resolved fail on every row with "The specified item does not exist.", while the rows stay at `PROCESS_STATUS` 0 as if they had never run. [confirmed for the error and status]

10. A sparse `EGP_SYSTEM_ITEMS_INTERFACE` row for each child org is enough for an org assignment: organization code, item number, description and item class were populated, with template and UOM blank, and every row succeeded. [confirmed as interface status SUC]

11. Re-running a partly successful file with `TRANSACTION_TYPE = CREATE` rejects everything already loaded with "An Item with the same name already exists." Before each reload, check `EGP_SYSTEM_ITEMS_B` in the target environment and send only the failed items, or change the transaction type for items that exist. [confirmed for the rejection]

### UOM

12. Put a valid Fusion UOM name in `PRIMARY_UOM_NAME`. Generic legacy units such as "Case" or "Pack" fail with "The value of the attribute Primary Unit of Measure isn't valid" when Fusion only has pack-size units such as Case12 or Case24, and a blank gives "Primary Unit of Measure is required. (EGP-2775633)". [confirmed]

13. Check a UOM crosswalk by item count, not by rows mapped. One-to-many values such as "Case of 24" or plain "Case" had no target yet were the most used, so about a third of approved items would have loaded without a primary UOM although every source value was "in" the crosswalk. [confirmed]

14. In crosswalk SQL, put `NVL` outside the scalar subquery; inside it never fires, because an unmatched value returns no row. Return the source value in the fallback text so gaps are visible, and guard case-insensitive matches with `MAX()` to avoid ORA-01427. [confirmed]

15. Secondary UOM, tracking and defaulting must agree. With both UOMs populated send `TRACKING_QUANTITY_IND = PS` and a `SECONDARY_DEFAULT_IND` such as `F`; with only a primary send `P` and leave the default blank. Otherwise expect "Secondary Default Control should not be set when Pricing and Tracking are Primary. (EGP-2775637)" or EGP-2775620, which requires a defaulting control when tracking or pricing is secondary. [confirmed for both errors; the derivation rule was a mapping decision]

16. Do not conclude that a UOM is missing from an exact match on code or name. Search code, name and description with wildcards in `INV_UNITS_OF_MEASURE_ALL_VL`, which includes disabled units, because codes rarely match legacy abbreviations (Pound was `LBR`, not LB). [confirmed]

17. Check both conversion tables: standard rows are in `INV_UOM_CONVERSIONS` with `INVENTORY_ITEM_ID = 0`, and interclass item conversions are in `INV_UOM_CLASS_CONVERSIONS`. Units in different classes, such as a weight and Each, have no standard conversion and need an item-specific one. [confirmed for the standard rows; the class table's role is reported]

### Template, class, lot, category and flexfields

18. Template and item class names must match the target environment exactly. A load failed on "The value of the attribute TEMPLATE_NAME isn't valid", then went from no successful rows to about half succeeding once environment-specific template and class names were used. Validate both lists in each environment before building the file. [confirmed]

19. "You can't set the attribute Expiration Date Calculation Basis because the Lot Control and Lot Expiration Control attributes aren't set. (EGP-2776420)" can hit almost every item in a load. Either set both lot attributes or stop sending the expiration basis, and check whether the template supplies it when the file does not. [confirmed for the error; the fix and template check are reported]

20. A catalog set to single assignment rejects a second category with "Items cannot be assigned to multiple categories for this catalog because the catalog is configured for single assignment category assignment. (EGP-2775085)". Send one category per item and catalog, and look up the existing assignment before a reload: a second attempt failed with "The Item Category assignment was not found." [confirmed for both errors; the cause of the second is reported]

21. Scan category and other lookup-fed columns for `#N/A` before loading. The item can be created successfully while its category row is rejected with "The value of the catalog ... or category #N/A attribute is not valid for the item assignment.", leaving an item without a category. [confirmed for the split result]

22. Item flexfield (EFF) errors can fail the whole item, so check values against the value sets and segment lengths before loading. Typical messages are "... is not in the list of values" and "... is too long, it must not contain more characters than the maximum allowable length ..."; placeholders such as NA fail too unless the value set contains them. [confirmed]

23. An attribute group must be attached to every item class that will use it, otherwise the import returns "The combination of attribute group ..., item class ... and data level Item is not defined." This is setup, so changing the file will not fix it. [confirmed for the error]

24. Save item files as UTF-8 and check accented text after every spreadsheet step. Corrupted characters surface as value-set errors ("... is not in the list of values"), which look like missing setup but no value-set change can fix. [reported cause; the garbled error text is confirmed]

### Cross-references, structures and SQL

25. Legacy item numbers load as cross-references with `ITEM_RELATIONSHIP_TYPE = ITEM_XREF` and a sub type that must exist in lookup `EGP_ITEM_XREF_TYPES`. Those codes are configured per environment: the same lookup had values in one environment and none in another, so compare it before each load. [confirmed for the lookup difference and for the xref/sub type being stored]

26. Item structure loads fail with "You must provide a valid unit of measure for item ..." (ACA-3600338) when `EGP_COMPONENTS_INTERFACE.PRIMARY_UOM_CODE` is empty, even if `PRIMARY_UOM_CODE_VALUE` holds a name or a valid code. Try populating `PRIMARY_UOM_CODE` itself. [confirmed for the failure; the fix is reported]

27. Give each component in a structure its own find number. Loading the same component again at find number 1 returns "The ... component is already in the structure with find number 1. (EGP-2776276)". Load component items first as well, or the row fails with "Component Item is either null or invalid." [confirmed for the errors; the causes are reported]

28. For an item extract, get the item class from `EGP_ITEM_CLASSES_VL` on `ITEM_CLASS_ID = ITEM_CATALOG_GROUP_ID`, categories from `EGP_ITEM_CATEGORIES`, and legacy numbers from `EGP_CROSS_REFERENCES`, keeping rows with a null `ORGANIZATION_ID` because those apply to all orgs. The item does not store its template name, and joining several child tables multiplies rows, so aggregate each child first. [confirmed: joins ran]

29. Check which inventory org each business function uses before promising that an item can be requisitioned. Procurement holds it in `PO_SYSTEM_PARAMETERS_ALL.INVENTORY_ORGANIZATION_ID` and requisitioning in `POR_REQ_BU_OPTIONS_ALL.INV_ORG_ID`; they can differ, so an item assigned only to the master org may be missing from requisitions. [confirmed that they differ; the effect is reported]

### Dynamics AX source

30. In Dynamics AX 2012 take the item UOM from `INVENTTABLEMODULE.UNITID`, which has one row per module type (0 inventory, 1 purchasing, 2 sales). AX has no single item status, lifecycle phase or template, so agree those as defaults or derivations with the business. [reported: from a conversion specification]

## On-hand and costing

1. Set the item conversion scope to active items plus inactive items that still have on-hand quantity. Selecting on active status alone leaves balances with no item to load against. [reported: scope rule from a conversion specification; the consequence is reasoning]

2. Before loading stock or using an Inventory destination, check each item in each org, not only in the master: org assignment exists, and the inventory item, stockable and transactable flags are Y. Items present only in the master org fail this check. [confirmed that the check finds real gaps]

3. Check that every location in scope has an inventory org. A location with a null `INVENTORY_ORGANIZATION_ID` in `HR_LOCATIONS_ALL_F_VL` cannot receive item assignments or stock, and it is easy to miss when the item-by-org matrix is built from a location list. [confirmed for the null; the effect on stock is reasoning]

4. Read `RESTRICT_SUBINVENTORIES_CODE` and `RESTRICT_LOCATORS_CODE` on the item before choosing load subinventories. A value of 2 was read as unrestricted and locator type 1 on the subinventory as no locator control, but neither was looked up, so verify the lookups first. [reported]

5. Do not look for the inventory valuation account on the subinventory: no account column was found there. It was attributed to Subledger Accounting and cost setup at posting, so read it from a posted receipt or the accounting rules. [reported]

6. In Dynamics AX, find each item's last movement from `INVENTTRANS` as the later of the last physical and last financial date, and ignore 1900-01-01, which means empty. This shows which items really move, because the stopped flags showed nothing: no item in the set had one. [confirmed: query ran]

7. In Dynamics AX, site and warehouse are not on the transaction row: join `INVENTDIM` on `INVENTDIMID`, `DATAAREAID` and `PARTITION`, treat an empty string as null, and keep the codes as text so leading zeros survive. [confirmed on price records; applying it to stock is reported]

8. In Dynamics AX, compare the item model group (`MODELGROUPID`) without regard to case and count the blanks before using it to separate stocked from non-stocked items. One extract held the same inventory value in two spellings, plus non-inventory and many blanks. [confirmed for the data pattern; using it as the stocked test is reported]
