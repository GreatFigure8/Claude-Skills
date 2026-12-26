"""What each portable Fusion skill covers. build.py reads this.

rest:   product -> shard -> resource names, or (resource, regex the rest of the path must match) pairs
tables: shard -> table names        hdl: (first, last) topic pairs in Oracle's HDL guide
fbdi:   product -> titles in Oracle's FBDI guide
"""
_LOV = ("actionsLOV actionReasonsLOV assignmentStatusTypesLov personTypesLOV legalEmployersLov hcmBusinessUnitsLOV "
        "jobsLovV2 gradesLov gradeStepsLOV gradeLaddersLov positionsLovV2 locationsLovV2 departmentsLovV2 "
        "reportingEstablishmentsLOV taxReportingUnitsLOV unionsLov bargainingUnitsLov collectiveAgreementsLov "
        "hcmContractsLOV hcmCountriesLov hrDocumentTypesLOV hcmExtendedLookupCodesLOV commonLookupsLOV rolesLOV "
        "userAccountsLOV disabilityOrganizationsLOV legislativeDataGroupsLOV")

AREAS = {
    "fusion-employee-mgmt": {
        "rest": {"hcm": {
            "person": [("workers", r"^(?!.*workRelationships)")],
            "employment": [("workers", r"workRelationships"), ("assignmentStatuses", ""), ("employmentTeamSeniorityDates", "")],
            "contacts-documents": "hcmContacts documentRecords personNotes areasOfResponsibility documentDeliveryPreferencesV2",
            "directory-access": "publicWorkers selfDetails userAccounts removePersonInformation emailAddrMigrations emps",
            "lovs": _LOV,
        }},
        "tables": {
            "person": "PER_PERSONS PER_ALL_PEOPLE_F PER_PERSON_NAMES_F PER_PEOPLE_LEGISLATIVE_F PER_EMAIL_ADDRESSES "
                      "PER_PHONES PER_PERSON_ADDR_USAGES_F PER_ADDRESSES_F PER_NATIONAL_IDENTIFIERS PER_CITIZENSHIPS "
                      "PER_PASSPORTS PER_VISAS_PERMITS_F PER_ETHNICITIES PER_RELIGIONS PER_DRIVERS_LICENSES "
                      "PER_DISABILITIES_F PER_IMAGES PER_EXT_APP_IDENTIFIERS PER_PERSON_DLVRY_METHODS "
                      "PER_PEOPLE_EXTRA_INFO_F PER_CONTACT_RELSHIPS_F HR_DOCUMENTS_OF_RECORD PER_USERS PER_USER_ROLES",
            "employment": "PER_PERIODS_OF_SERVICE PER_ALL_ASSIGNMENTS_M PER_ASSIGNMENT_SUPERVISORS_F "
                          "PER_ASSIGN_WORK_MEASURES_F PER_ASSIGN_GRADE_STEPS_F PER_ASSIGNMENT_EXTRA_INFO_M "
                          "PER_CONTRACTS_F PER_PERSON_TYPE_USAGES_M PER_SENIORITY_DATES_F PER_SENIORITY_HOURS "
                          "PER_WORKING_HOUR_PATTERNS_F PER_ASG_ELIGIBLE_JOBS PER_ASG_RESPONSIBILITIES "
                          "PER_ASSIGNMENT_NOTES PER_ACTION_OCCURRENCES PER_PERSON_TYPES PER_ASSIGNMENT_STATUS_TYPES "
                          "PER_PEOPLE_GROUPS PER_LEGAL_EMPLOYERS HRC_INTEGRATION_KEY_MAP",
        },
        "hdl": [("overview-of-loading-workers.html", "examples-of-loading-user-update-requests.html")],
        "hdl_extra": ["tutorial-hdl-create-new-hires/index.html"],
    },
    "fusion-workforce-structures-mgmt": {
        "rest": {"hcm": {
            "structures": "jobs jobFamilies grades gradeRates gradeLadders positions organizations locations locationsV2",
            "lovs": "jobsLov jobsLovV2 jobFamiliesLov gradesLov gradeStepsLOV gradeRatesLOV gradeLaddersLov positionsLov "
                    "positionsLovV2 positionTreeNodesLOV departmentsLov departmentsLovV2 departmentTreeNodesLOV "
                    "organizationTreeNodesLOV organizationClassificationsLOV locationsLov locationsLovV2 legalEmployersLov "
                    "hcmBusinessUnitsLOV reportingEstablishmentsLOV taxReportingUnitsLOV legislativeDataGroupsLOV "
                    "collectiveAgreementsLov unionsLov commonLookupsLOV hcmCountriesLov",
        }},
        "tables": {
            "jobs-grades": "PER_JOBS_F PER_JOBS_F_TL PER_JOB_FAMILY_F PER_JOB_LEG_F PER_JOB_EXTRA_INFO_F PER_JOB_EVALUATIONS "
                           "PER_VALID_GRADES_F PER_GRADES_F PER_GRADES_F_TL PER_GRADE_STEPS_F PER_GRADE_STEPS_F_TL "
                           "PER_GRADES_IN_LADDERS_F PER_GRADE_LADDERS_F PER_GRADE_LADDERS_F_TL PER_GRADE_LEG_F PER_RATES_F "
                           "PER_RATE_VALUES_F",
            "positions": "HR_ALL_POSITIONS_F HR_ALL_POSITIONS_F_TL PER_POSITION_HIERARCHY_F PER_POSITION_LEG_F "
                         "PER_POSITION_EXTRA_INFO_F PER_POSITION_BUDGETS PER_POS_FUNDING_POSITIONS_F PER_POS_TREE_NODE",
            "locations-organizations": "PER_LOCATIONS PER_LOCATION_DETAILS_F PER_LOCATION_DETAILS_F_TL PER_LOC_ADDRESS_USAGES_F "
                                       "PER_ADDRESSES_F PER_LOCATION_LEG_F PER_LOCATION_EXTRA_INFO_F HR_LOCATIONS_ALL "
                                       "HR_ALL_ORGANIZATION_UNITS_F HR_ORGANIZATION_UNITS_F_TL HR_ORG_UNIT_CLASSIFICATIONS_F "
                                       "HR_ORGANIZATION_INFORMATION_F PER_DEPARTMENTS PER_ORG_TREE_NODE PER_LEGAL_EMPLOYERS "
                                       "FND_SETID_SETS HRC_INTEGRATION_KEY_MAP",
        },
        "hdl": [("overview-of-loading-work-structures.html", "examples-of-loading-areas-of-responsibility-templates.html"),
                ("guidelines-for-loading-progression-grade-ladders.html", "examples-of-loading-progression-rules.html")],
    },
    "fusion-compensation-mgmt": {
        "rest": {"hcm": {
            "salary": "salaries compensationManagerSummaries compensationPeerSalaryPercentiles workforceCompensationColumns "
                      "workforceCompensationReportees compensationStockProfiles gradeRates",
            "lovs": "salaryBasisLov gradeRatesLOV gradesLov actionsLOV actionReasonsLOV legislativeDataGroupsLOV commonLookupsLOV",
        }},
        "tables": {"salary": "CMP_SALARY CMP_SALARY_BASES CMP_SALARY_BASES_VL CMP_SALARY_COMPONENTS CMP_SALARY_SIMPLE_COMPNTS "
                             "CMP_SALARY_PAY_COMPONENTS CMP_BASIS_SIMPLE_COMPONENTS CMP_BASIS_PAY_RATES CMP_SALARY_V "
                             "CMP_ASG_SALARY_RATE_COMPTS_V CMP_ASG_SALARY_SIMPLE_CMPTS_V PAY_RATE_DEFINITIONS_F PAY_RATE_VALUES "
                             "PER_RATES_F PER_RATE_VALUES_F PER_GRADES_F PER_ALL_ASSIGNMENTS_M PER_ASSIGN_WORK_MEASURES_F "
                             "HRC_INTEGRATION_KEY_MAP"},
        "hdl": [("overview-of-loading-salary-bases.html", "examples-of-loading-salary-range-differential-profiles-and.html")],
    },
    "fusion-payables-mgmt": {
        "rest": {"fin": {
            "invoices": "invoices payablesInterfaceInvoices invoiceHolds interimDocumentsPayables invoiceApprovalsAndNotificationsHistory",
            "payments": "payablesPayments payablesPaymentRuns paymentProcessRequests paymentsExternalPayees externalBankAccounts",
            "setup-lovs": "erpintegrations payablesOptions payablesPaymentTerms payablesPaymentTermsLOV payablesDistributionSets "
                          "payablesInvoiceHoldsLOV payablesInvoiceTolerances payablesInterfaceRejectionsLOV "
                          "payablesAndProcurementOptions payablesCalendarTypes disbursementPaymentMethodsLOV accountCombinationsLOV",
        }, "prc": {"suppliers": "suppliers suppliersLOV supplierNumbering"}},
        "tables": {
            "invoices": "AP_INVOICES_ALL AP_INVOICE_LINES_ALL AP_INVOICE_DISTRIBUTIONS_ALL AP_PAYMENT_SCHEDULES_ALL AP_HOLDS_ALL "
                        "AP_INVOICE_PAYMENTS_ALL AP_CHECKS_ALL AP_TERMS_B AP_TERMS_TL AP_TERMS_LINES AP_INVOICES_INTERFACE "
                        "AP_INVOICE_LINES_INTERFACE AP_INTERFACE_REJECTIONS",
            "suppliers": "POZ_SUPPLIERS POZ_SUPPLIERS_PII POZ_SUPPLIER_SITES_ALL_M POZ_SITE_ASSIGNMENTS_ALL_M POZ_SUPPLIER_CONTACTS "
                         "POZ_SUPPLIERS_INT POZ_SUP_ADDRESSES_INT POZ_SUPPLIER_SITES_INT POZ_SITE_ASSIGNMENTS_INT "
                         "POZ_SUP_CONTACTS_INT POZ_SUPPLIER_INT_REJECTIONS IBY_EXTERNAL_PAYEES_ALL IBY_EXT_BANK_ACCOUNTS "
                         "IBY_PMT_INSTR_USES_ALL ZX_PARTY_TAX_PROFILE FUN_ALL_BUSINESS_UNITS_V HZ_PARTIES HZ_PARTY_SITES HZ_LOCATIONS",
        },
        "fbdi": {"fin": ["Payables Standard Invoice Import", "Payables Payment Request Import", "Supplier Bank Account Import"],
                 "prc": ["Import Suppliers", "Import Supplier Addresses", "Import Supplier Sites", "Import Supplier Site Assignments",
                         "Import Supplier Contacts"]},
    },
    "fusion-receivables-mgmt": {
        "rest": {"fin": {
            "transactions": "receivablesInvoices receivablesCreditMemos autoInvoiceInterfaceLines receivablesAdjustments receivablesDisputes",
            "receipts-customers": "standardReceipts receiptMethods receiptMethodAssignments receivablesCustomerAccountActivities "
                                  "receivablesCustomerAccountSiteActivities customerAccountSitesLOV",
            "setup-lovs": "erpintegrations receivablesBusinessUnitsLOV paymentTermsLOV accountCombinationsLOV",
        }},
        "tables": {
            "transactions": "RA_CUSTOMER_TRX_ALL RA_CUSTOMER_TRX_LINES_ALL RA_CUST_TRX_LINE_GL_DIST_ALL RA_CUST_TRX_TYPES_ALL "
                            "RA_BATCH_SOURCES_ALL RA_TERMS_B RA_TERMS_TL RA_INTERFACE_LINES_ALL RA_INTERFACE_DISTRIBUTIONS_ALL "
                            "RA_INTERFACE_ERRORS_ALL AR_PAYMENT_SCHEDULES_ALL AR_CASH_RECEIPTS_ALL AR_CASH_RECEIPT_HISTORY_ALL "
                            "AR_RECEIVABLE_APPLICATIONS_ALL AR_ADJUSTMENTS_ALL AR_RECEIVABLES_TRX_ALL AR_MEMO_LINES_ALL_B "
                            "FUN_ALL_BUSINESS_UNITS_V",
            "customers": "HZ_PARTIES HZ_ORGANIZATION_PROFILES HZ_PARTY_SITES HZ_PARTY_SITE_USES HZ_LOCATIONS HZ_CUST_ACCOUNTS "
                         "HZ_CUST_ACCT_SITES_ALL HZ_CUST_SITE_USES_ALL HZ_CUSTOMER_PROFILES_F HZ_CUST_PROFILE_AMTS_F "
                         "HZ_CUST_PROFILE_CLASSES HZ_CONTACT_POINTS HZ_RELATIONSHIPS HZ_CUST_ACCOUNT_ROLES "
                         "HZ_ORIG_SYS_REFERENCES HZ_IMP_PARTIES_T HZ_IMP_PARTYSITES_T HZ_IMP_LOCATIONS_T HZ_IMP_ACCOUNTS_T "
                         "HZ_IMP_ACCTSITES_T HZ_IMP_ACCTSITEUSES_T HZ_IMP_ERRORS",
        },
        "fbdi": {"fin": ["AutoInvoice Import", "Receivables Standard Receipt Import", "Customer Import", "Upload Customers"]},
    },
    "fusion-assets-mgmt": {
        "rest": {"fin": {"assets": "fixedAssetBooksLOV fixedAssetCategoriesLOV leaseAssets erpintegrations accountCombinationsLOV"}},
        "tables": {"assets": "FA_ADDITIONS_B FA_ADDITIONS_TL FA_BOOKS FA_BOOK_CONTROLS FA_CATEGORIES_B FA_CATEGORY_BOOKS "
                             "FA_CATEGORY_BOOK_DEFAULTS FA_DEPRN_SUMMARY FA_DEPRN_DETAIL FA_DEPRN_PERIODS FA_DISTRIBUTION_HISTORY "
                             "FA_LOCATIONS FA_METHODS FA_TRANSACTION_HEADERS FA_ASSET_INVOICES FA_ASSET_HISTORY FA_ASSET_KEYWORDS "
                             "FA_RETIREMENTS FA_MASS_ADDITIONS FA_MASSADD_DISTRIBUTIONS FA_CONVENTION_TYPES FA_CALENDAR_PERIODS "
                             "GL_CODE_COMBINATIONS"},
        "fbdi": {"fin": ["Fixed Asset Mass Additions Import", "Fixed Asset Mass Adjustments Import", "Fixed Asset Mass Retirements Import",
                         "Fixed Asset Mass Transfers Import", "Physical Inventory Interface"]},
    },
    "fusion-ledger-mgmt": {
        "rest": {"fin": {
            "journals-balances": "journalBatches ledgerBalances currencyRates erpintegrations",
            "setup-lovs": "ledgersLOV dataAccessSetLedgersLOV chartOfAccountsLOV chartOfAccountsFilters accountCombinationsLOV "
                          "accountingCalendarsLOV accountingPeriodsLOV accountingPeriodStatusLOV journalSourcesLOV "
                          "journalCategoriesLOV currencyConversionTypesLOV",
        }},
        "tables": {"ledger": "GL_LEDGERS GL_CODE_COMBINATIONS GL_BALANCES GL_JE_BATCHES GL_JE_HEADERS GL_JE_LINES GL_JE_SOURCES_B "
                             "GL_JE_CATEGORIES_B GL_JE_SOURCES_TL GL_JE_CATEGORIES_TL GL_PERIODS GL_PERIOD_STATUSES GL_INTERFACE "
                             "GL_DAILY_RATES GL_DAILY_RATES_INTERFACE GL_LEDGER_NORM_SEG_VALS GL_IMPORT_REFERENCES XLA_AE_HEADERS "
                             "XLA_AE_LINES XLA_TRANSACTION_ENTITIES XLA_EVENTS XLA_DISTRIBUTION_LINKS FND_VS_VALUE_SETS FND_VS_VALUES_B "
                             "FND_VS_VALUES_TL FND_KF_SEGMENTS_B FND_KF_STRUCTURES_B"},
        "fbdi": {"fin": ["Journal Import", "Import General Ledger Budget Balances", "Import and Calculate Daily Rates", "Import Account Combinations", "Cross-Validation Rules Import",
                         "Import Segment Values and Hierarchies"]},
    },
    "fusion-inventory-mgmt": {
        "rest": {"scm": {
            "items": "itemsV2 itemClassesV2 itemTemplates itemStatuses itemCatalogs itemCategoryAssignments itemBatches "
                     "tradingPartnerItemsV2 relatedItemRelationships unitOfMeasureClasses unitsOfMeasure unitOfMeasureConversions",
            "inventory": "inventoryOrganizations subinventories subinventoryItems activeLocators locatorItems inventoryOnhandBalances "
                         "onhandQuantityDetails inventoryStagedTransactions inventoryTransactions inventoryCompletedTransactions "
                         "inventoryItemLots inventoryItemSerialNumbers inventoryTransactionTypes inventoryTransactionReasons "
                         "inventoryReservations",
            "costing": "standardCosts itemCosts costAdjustments costElementsLOV costInventoryOrgsLOV",
        }, "fin": {"load": "erpintegrations"}},
        "tables": {
            "items": "EGP_SYSTEM_ITEMS_B EGP_SYSTEM_ITEMS_TL EGP_ITEM_REVISIONS_B EGP_ITEM_CATEGORIES EGP_CATEGORIES_B EGP_CATEGORIES_TL "
                     "EGP_CATEGORY_SETS_B EGP_ITEM_CLASSES_B EGP_ITEM_RELATIONSHIPS_B EGP_TRADING_PARTNER_ITEMS "
                     "EGP_SYSTEM_ITEMS_INTERFACE EGP_ITEM_CATEGORIES_INTERFACE EGP_ITEM_REVISIONS_INTERFACE EGP_IMPORT_ERRORS EGP_ITEM_CLASSES_VL "
                     "EGO_ITEM_ASSOCIATIONS_INTF EGP_ITEM_RELATIONSHIPS_INTF EGP_COMPONENTS_INTERFACE EGP_CROSS_REFERENCES",
            "inventory": "INV_ORG_PARAMETERS INV_ORGANIZATION_DEFINITIONS_V INV_SECONDARY_INVENTORIES INV_ITEM_LOCATIONS "
                         "INV_ITEM_SUB_INVENTORIES INV_ONHAND_QUANTITIES_DETAIL INV_MATERIAL_TXNS INV_LOT_NUMBERS INV_SERIAL_NUMBERS "
                         "INV_TRANSACTION_TYPES_B INV_TRANSACTIONS_INTERFACE INV_TRANSACTION_LOTS_INTERFACE INV_SERIAL_NUMBERS_INTERFACE "
                         "INV_UNITS_OF_MEASURE_B INV_UNITS_OF_MEASURE_TL INV_UOM_CLASSES_B INV_UOM_CONVERSIONS INV_UOM_CLASS_CONVERSIONS",
            "costing": "CST_COST_ORG_BOOKS CST_COST_INV_ORGS CST_STD_COSTS CST_STD_COST_DETAILS CST_INTERFACE_STD_COST_HEADERS "
                       "CST_INTERFACE_STD_COST_DETAILS CST_ONHAND_V",
        },
        "fbdi": {"scm": ["Item", "Inventory Transaction Import", "Standard Costs", "Inventory Balance Message Import",
                         "Reference Org Item Import"]},
    },
}
