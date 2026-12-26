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
    "fusion-absence-mgmt": {
        "rest": {"hcm": {
            "absences": "absences absenceCalendars absenceNoEntitlements planBalances",
            "lovs": "absenceTypesLOV absenceTypeReasonsLOV absencePlansLOV absenceBusinessTitlesLOV legalEmployersLov "
                    "legislativeDataGroupsLOV commonLookupsLOV",
        }},
        "tables": {
            "entries": "ANC_PER_ABS_ENTRIES ANC_PER_ABS_ENTRY_DTLS ANC_PER_ABS_DAILY_DTLS ANC_PER_ABS_PLAN_ENTRIES ANC_PER_ABS_TYPE_ENTRIES "
                       "ANC_PER_ABS_MATERNITY ANC_PER_ABS_CERTS ANC_PER_ABS_AGRMNTS ANC_PER_ABS_AGRMNT_ENT ANC_PER_CASE_ABSENCES "
                       "ANC_PER_PLAN_ENROLLMENT ANC_PER_ACCRUAL_ENTRIES ANC_PER_ACRL_ENTRY_DTLS ANC_PER_ABS_PLN_SUMM_ENT "
                       "ANC_PER_ABS_QUAL_ENTL ANC_PER_EVENTS ANC_PROCESS_MESSAGES ANC_PER_ABS_ENTRIES_V ANC_ACCRUAL_BALANCES_V "
                       "PER_ALL_PEOPLE_F PER_PERSON_NAMES_F PER_ALL_ASSIGNMENTS_M HRC_INTEGRATION_KEY_MAP",
            "setup": "ANC_ABSENCE_TYPES_F ANC_ABSENCE_TYPES_F_TL ANC_ABSENCE_TYPES_VL ANC_ABSENCE_PLANS_F ANC_ABSENCE_PLANS_F_TL "
                     "ANC_ABSENCE_PLANS_VL ANC_ABSENCE_REASONS_F ANC_ABSENCE_REASONS_F_TL ANC_ABSENCE_TYPE_REASONS_F "
                     "ANC_ABSENCE_TYPE_PLANS_F ANC_ABSENCE_CATEGORIES_F ANC_ABSENCE_PATTERNS_F ANC_ABS_CERTIFICATIONS_F "
                     "ANC_ACCRUAL_BANDS_F ANC_ENTL_BANDS_F ANC_ENTL_BANDS_DTL_F ANC_PLAN_ELIG_PROFILES_F ANC_ABSENCE_AGREEMENTS_F",
        },
        "hdl": [("guidelines-for-loading-absence-cases.html", "guidelines-for-loading-absence-cases.html"),
                ("guidelines-for-loading-calendar-events.html", "guidelines-for-loading-calendar-events.html"),
                ("guidelines-for-loading-absence-entry.html", "examples-of-loading-carryover-balance.html")],
    },
    "fusion-time-mgmt": {
        "rest": {"hcm": {
            "time": "timeRecordEventRequests timeRecordGroups timeRecords timeEventRequests timeEvents webClockEvents "
                    "statusChangeRequests attendanceViolations timeAttributes timeAttributeValues timeLayoutSets timeGeofences",
            "scheduling": "scheduleRequests workforceScheduleDefinitions workforceScheduleShifts workloadPlans staffingVolumes "
                          "schedulingShiftsLOV",
            "lovs": "timeCardsLOV timeCardFieldValuesLOV timeCategoriesLOV workforceRuleMessagesLOV payrollTimePeriodsLOV "
                    "payrollElementDefinitionsLOV absenceTypesLOV commonLookupsLOV",
        }},
        "tables": {
            "time": "HWM_TM_REC HWM_TM_REC_GRP HWM_TM_REC_GRP_USAGES HWM_TM_REC_GRP_SUM HWM_TM_REP_ATRBS HWM_TM_REP_ATRB_USAGES "
                    "HWM_TM_REP_MSGS HWM_TM_ATRB_FLDS_B HWM_TM_ATRB_FLDS_VL HWM_TM_STATUSES HWM_TM_STATUS_DEF_B HWM_TM_EVENTS "
                    "HWM_TM_EVENT_ATRBS HWM_TM_EVENT_REQS HWM_TM_REC_EVENTS HWM_TM_REC_EVENT_REQS HWM_TM_REC_CHANGES HWM_XFR_TRANS "
                    "HWM_EXT_TIMECARD_HDR_V HWM_EXT_TIMECARD_DETAIL_V HWM_EXT_TIMEENTRY_XFR_V HWM_TIMECARDS HWM_TIME_ENTRIES "
                    "PER_ALL_PEOPLE_F PER_PERSON_NAMES_F PER_ALL_ASSIGNMENTS_M PAY_ELEMENT_TYPES_F HRC_INTEGRATION_KEY_MAP",
            "setup-schedules": "HWM_RULES HWM_RULE_SETS_F HWM_TCATS_B HWM_GRPS_B HWM_GRP_MEMBERS_F HWM_RP_TM_PERIODS_B HWM_RP_TM_PATTERNS "
                               "HWM_TCSMRS_B HWM_ATTENDANCE_VIOLATIONS HTS_SCHEDULES HTS_SCHEDULE_SHIFTS HTS_SCHEDULE_SHIFT_DETAILS "
                               "HTS_SHIFTS_B HTS_SHIFTS_TL HTS_WORK_PATTERNS_B HTS_WORK_PATTERN_ASSIGNMENTS HTS_WORK_PATTERN_SHIFTS "
                               "HTS_SCHED_UNITS HTS_WORKLOAD_PLANS HTS_WORKLOADS HTS_STAFFING_VOLUMES PER_SCHEDULE_ASSIGNMENTS "
                               "ZMM_SR_SCHEDULES_VL ZMM_SR_SHIFTS_VL",
        },
        "hdl": [("examples-of-loading-resource-exceptions.html", "examples-of-loading-time-and-labor-event-actions.html"),
                ("guidelines-for-loading-time-record-groups.html", "examples-of-loading-time-record-groups.html"),
                ("guidelines-for-loading-worker-schedules.html", "examples-of-updating-worker-workforce-schedules.html"),
                ("overview-of-loading-enterprise-shifts.html", "example-of-loading-an-event-action-for-time-card-resubmission.html"),
                ("example-of-loading-payroll-time-cards.html", "how-you-roll-back-payroll-time-cards.html")],
    },
    "fusion-payroll-mgmt": {
        "rest": {"hcm": {
            "entries-payments": "elementEntries calculationEntries payrollRelationships personalPaymentMethods assignmentCosting "
                                "payrollRelationshipCosting payAdvances payslips payrollDocumentRecords userDefinedTables",
            "flows-results": "flowInstances flowPatterns processResults personProcessResults objectProcessResults "
                             "payrollActivityCenterStatistics",
            "lovs": "payrollDefinitionsLOV payrollElementDefinitionsLOV payrollInputValuesLOV payrollBalanceDefinitionsLOV "
                    "payrollTimePeriodsLOV payrollTimeDefinitionsLOV payrollStatutoryUnitsLOV payrollGenericLOV "
                    "organizationPaymentMethodsLOV flowInstancesLOV flowPatternsLOV flowParameterValuesLOV legislativeDataGroupsLOV "
                    "taxReportingUnitsLOV extractCalculationCardTemplates fastFormulaDatabaseItems fastFormulaFunctions "
                    "fastFormulaGlobals commonLookupsLOV",
        }},
        "tables": {
            "entries-cards": "PAY_PAY_RELATIONSHIPS_DN PAY_REL_GROUPS_DN PAY_ASSIGNED_PAYROLLS_DN PAY_ASSIGNED_PAYROLLS_F PAY_ELEMENT_ENTRIES_F "
                             "PAY_ELEMENT_ENTRY_VALUES_F PAY_ENTRY_USAGES PAY_PERSON_PAY_METHODS_F PAY_PERSONAL_PAYMENT_METHODS_F "
                             "PAY_ORG_PAY_METHODS_F PAY_ORG_PAY_METHODS_VL PAY_BANK_ACCOUNTS PAY_DIR_CARDS_F PAY_DIR_CARD_COMPONENTS_F "
                             "PAY_DIR_COMP_DETAILS_F PAY_DIR_REP_CARDS_F PAY_DIR_REP_CARD_USAGES_F PAY_VALUE_DEFINITIONS_F "
                             "PAY_RANGE_ITEMS_F PAY_COST_ALLOCATIONS_F PAY_COST_ALLOC_ACCOUNTS PER_ALL_PEOPLE_F PER_PERSON_NAMES_F "
                             "PER_ALL_ASSIGNMENTS_M HRC_INTEGRATION_KEY_MAP",
            "setup": "PAY_ALL_PAYROLLS_F PAY_TIME_PERIODS PAY_TIME_DEFINITIONS PAY_CONSOLIDATION_SETS PAY_ELEMENT_TYPES_F PAY_ELEMENT_TYPES_TL "
                     "PAY_ELEMENT_TYPES_VL PAY_ELE_CLASSIFICATIONS PAY_INPUT_VALUES_F PAY_INPUT_VALUES_TL PAY_INPUT_VALUES_VL PAY_ELEMENT_LINKS_F "
                     "PAY_BALANCE_TYPES PAY_BALANCE_TYPES_TL PAY_BALANCE_TYPES_VL PAY_BALANCE_DIMENSIONS PAY_DIMENSION_USAGES "
                     "PAY_BALANCE_FEEDS_F PAY_DEFINED_BALANCES PAY_DIR_CARD_DEFINITIONS PAY_DIR_CARD_COMP_DEFS_F "
                     "PER_LEGISLATIVE_DATA_GROUPS PER_LEGISLATIVE_DATA_GROUPS_VL FF_FORMULAS_F FF_USER_TABLES FF_USER_COLUMN_INSTANCES_F",
            "runs-results": "PAY_FLOWS PAY_FLOW_INSTANCES PAY_FLOW_TASK_INSTANCES PAY_REQUESTS PAY_PAYROLL_ACTIONS PAY_PAYROLL_REL_ACTIONS "
                            "PAY_ACTION_CLASSES PAY_ACTION_INTERLOCKS PAY_RUN_TYPES_F PAY_RUN_RESULTS PAY_RUN_RESULT_VALUES PAY_RUN_BALANCES "
                            "PAY_PRE_PAYMENTS PAY_COSTS PAY_MESSAGE_LINES PAY_BAL_ADJ_HEADERS PAY_BAL_ADJ_LINES PAY_XLA_EVENTS",
        },
        "hdl": [("overview-of-loading-payroll-details.html", "example-of-loading-pensions-calculation-card-for-ireland.html")],
    },
    "fusion-benefits-mgmt": {
        "rest": {"hcm": {
            "enrollment": "benefitEnrollments benefitEnrollmentOpportunities benefitPlansComparison benefitGroups benefitBillCalendars "
                          "benefitYearPeriods eligibilityObjects eligibilityObjectResults healthCareFsaCalculator "
                          "dependentCareFsaCalculator healthSavingsAccountCalculator",
            "lovs": "benefitPlansLOV benefitPlanTypesLOV benefitProgramsLOV benefitOptionsLOV benefitGroupsLOV benefitPlansComparisonLOV "
                    "lifeEventsLOV eligibilityProfilesLOV eligiblePlansLOV eligibleOptionsLOV eligibleContactsLOV "
                    "benefitsFastFormulasLOV benefitsFastFormulaTypesLOV commonLookupsLOV",
        }},
        "tables": {
            "enrollment": "BEN_PRTT_ENRT_RSLT BEN_PRTT_RT_VAL BEN_ELIG_CVRD_DPNT BEN_PL_BNF BEN_PER_IN_LER BEN_PTNL_LER_FOR_PER BEN_ELIG_PER_F "
                          "BEN_ELIG_PER_OPT_F BEN_ELIG_PER_ELCTBL_CHC BEN_ENRT_BNFT BEN_ENRT_RT BEN_PIL_ELCTBL_CHC_POPL BEN_PRTT_ENRT_ACTN "
                          "BEN_PRTT_ENRT_CTFN_PRVDD BEN_PER_BENEFIT_GROUP_F BEN_PER_BNFTS_BAL_F BEN_PER_LE_HABITS_COV_F BEN_PER_BNF_ORG "
                          "BEN_BILL_CHARGES BEN_BILL_PAYMENTS BEN_EXTRACT_REQUEST BEN_EXTRACT_REQ_DETAILS PER_ALL_PEOPLE_F PER_PERSON_NAMES_F "
                          "PER_CONTACT_RELSHIPS_F PER_ALL_ASSIGNMENTS_M HRC_INTEGRATION_KEY_MAP",
            "setup": "BEN_PGM_F BEN_PL_F BEN_PL_TYP_F BEN_OPT_F BEN_OIPL_F BEN_PLIP_F BEN_PTIP_F BEN_OIPLIP_F BEN_LER_F BEN_LEE_RSN_F "
                     "BEN_ENRT_PERD BEN_YR_PERD BEN_POPL_YR_PERD BEN_ACTY_BASE_RT_F BEN_VRBL_RT_PRFL_F BEN_CVG_AMT_CALC_MTHD_F "
                     "BEN_ELIGY_PRFL BEN_PRTN_ELIG_F BEN_PRTN_ELIG_PRFL_F BEN_BENFTS_GRP BEN_BNFTS_BAL_F BEN_ACTN_TYP BEN_PL_CARRIER "
                     "BEN_DSGN_RQMT_F",
        },
        "hdl": [("example-of-loading-beneficiary-enrollments.html", "example-of-loading-person-habits.html")],
    },
    "fusion-talent-mgmt": {
        "rest": {"hcm": {
            "profiles-skills": "talentPersonProfiles careerInterests talentExternalCandidatesLOV talentRatings talentCareerInsights "
                               "talentSkillAssociations talentProviderSkillItems talentProviderCertificationItems personalIntents "
                               "developmentIntents",
            "goals": "performanceGoals libraryGoals goalPlans goalPlanAssignees goalPlanGoalWeights goalActions goalsProgressDetails perfCycles "
                     "devGoalPersonDetails searchGoals",
            "performance-feedback": "performanceEvaluations checkInDocuments givenFeedbacks talentReviewTasks "
                                    "talentReviewTemplateConfigRatings questionnaires questions questionnaireParticipants questionnaireTemplates",
            "lovs": "contentItemsLov contentTypesLOV profilesLov profileTypeSectionsLOV talentProfileItemsLOV talentProfileSectionSubscribersLOV "
                    "ratingModelsLOV ratingLevelsLOV reviewPeriodsLOV goalPlansLOV goalPlanSetsLOV libraryGoalsLOV successionPlansLOV "
                    "talentPoolsLOV performanceTemplateDocumentNamesLOV performanceTemplateTaskNamesLOV checkInTemplatesLOV "
                    "questionnairesLOV questionsLOV majorsLOV commonLookupsLOV",
        }},
        "tables": {
            "profiles": "HRT_PROFILES_B HRT_PROFILES_TL HRT_PROFILE_ITEMS HRT_PROFILE_RELATIONS HRT_PROFILE_TYPES_B HRT_PROFILE_TYP_SECTIONS "
                        "HRT_CONTENT_ITEMS_B HRT_CONTENT_ITEMS_TL HRT_CONTENT_ITEMS_VL HRT_CONTENT_TYPES_B HRT_CONTENT_TYPES_TL "
                        "HRT_CONTENT_ITEM_RLATS HRT_RATING_MODELS_B HRT_RATING_MODELS_TL HRT_RATING_LEVELS_B HRT_RATING_LEVELS_TL "
                        "HRT_QUALIFIERS_B HRT_QUALIFIER_SETS_B HRT_ESTABLISHMENTS_B HRT_REVIEW_PERIODS_B HRT_POOLS_B HRT_POOL_MEMBERS "
                        "HRT_SKILLS_ASSIGNMENTS HRT_SKILLS_ASSIGNEE",
            "goals-performance": "HRG_GOALS HRG_GOAL_MEASUREMENTS HRG_GOAL_ALIGNMENTS HRG_GOAL_ACTIONS HRG_GOAL_PLANS_B HRG_GOAL_PLANS_TL "
                                 "HRG_GOAL_PLAN_GOALS HRG_GOAL_PLN_ASSIGNMENTS HRG_GOAL_PLAN_SETS_B HRA_EVALUATIONS HRA_EVAL_PARTICIPANTS "
                                 "HRA_EVAL_ROLES HRA_EVAL_SECTIONS HRA_EVAL_ITEMS HRA_EVAL_RATINGS HRA_EVAL_STEPS HRA_CHECK_IN_MEETINGS "
                                 "HRA_FEEDBACK_REQUEST HRA_FEEDBACK_RESPONSE HRA_DOC_TYPES_B",
            "succession-review": "HRM_PLANS HRM_PLAN_CANDIDATES HRM_PLAN_INCUMBENTS HRM_PLAN_OWNERS HRM_PLAN_TALENTPOOLS HRM_PLAN_EXTERNAL_CANDIDATES "
                                 "HRR_MEETINGS HRR_MEETING_REVIEWEES HRR_MEETING_PARTICIPANTS HRR_DASHBOARDS HRQ_QUESTIONNAIRES_B HRQ_QUESTIONS_B "
                                 "HRQ_QSTN_RESPONSES HRQ_QSTNR_RESPONSES HRQ_QSTNR_PARTICIPANTS PER_ALL_PEOPLE_F PER_PERSON_NAMES_F "
                                 "PER_ALL_ASSIGNMENTS_M HRC_INTEGRATION_KEY_MAP",
        },
        "hdl": [("guidelines-for-loading-skills.html", "guidelines-for-loading-skills.html"),
                ("overview-of-loading-goals-goal-plans-and-goal-plan-sets.html", "examples-of-loading-questionnaires.html")],
    },
    "fusion-recruiting-mgmt": {
        "rest": {"hcm": {
            "requisitions-offers": "recruitingJobRequisitions recruitingJobOffers recruitingJobOfferActions recruitingUICreateOrUpdateJobOffers "
                                   "jobDistributionDetails jobPostingDetails",
            "candidates": "recruitingCandidates recruitingCandidateDetails recruitingCandidateDuplicates recruitingCandidateExtraInformation "
                          "recruitingCandidatePIIData recruitingJobApplications recruitingUIProspects recruitingAgencyCandidatesLOV",
            "career-sites": "recruitingCESites recruitingCEJobRequisitions recruitingCEJobRequisitionDetails recruitingCECandidates "
                            "recruitingCEJobApplications recruitingCEApplyFlows recruitingCEReferrals recruitingCESourceTrackings "
                            "recruitingICEJobRequisitions recruitingICEJobApplications recruitingJobSitePostedJobs "
                            "recruitingJobSiteCandidates recruitingJobSiteJobApplications recruitingJobSiteApplyFlows",
            "partners": "bcCandidateDetails bcCandidateResults bcScreeningPackages recruitingAssessmentAccountPackages "
                        "recruitingCandidateAssessmentResults recruitingBGCheckAccountPackages recruitingTaxCreditsAccountPackages "
                        "recruitingTaxCreditsCandidateDetails recruitingTaxCreditsCandidateResults recruitingPartnerCandidateDetails",
            "lovs": "recruitingJobRequisitionsLOV recruitingCandidatesLOV recruitingJobOffersLOV recruitingCandidatePoolsLOV "
                    "recruitingJobRequisitionTemplatesLOV recruitingLocationsLOV recruitingOrganizationsLOV recruitingRepresentativesLOV "
                    "recruitingSourcesLOV recruitingSourceMediumsLOV recruitingApplyFlowsLOV recruitingCESitesLOV recruitingPersonTypesLOV "
                    "recruitingGeographyHierarchyLocationsLOV recruitingHierarchyLocations recruitingJobFamilies recruitingTPPartnersLOV "
                    "commonLookupsLOV",
        }},
        "tables": {
            "requisitions-applications": "IRC_REQUISITIONS_B IRC_REQUISITIONS_TL IRC_REQUISITIONS_VL IRC_REQ_LOCATIONS IRC_REQ_WORK_LOCATIONS "
                                         "IRC_REQ_LANGUAGES IRC_PUBLISHED_JOBS IRC_TEAM_MEMBERS IRC_DESCRIPTIONS_B IRC_DESC_VERSIONS_B "
                                         "IRC_SUBMISSIONS IRC_CS_PROGRESS_HISTORY IRC_PROCESSES_B IRC_PHASES_B IRC_PHASES_TL IRC_PHASES_VL "
                                         "IRC_STATES_B IRC_STATES_TL IRC_STATES_VL IRC_LC_REASONS_B IRC_OFFERS IRC_IS_INTERVIEWS "
                                         "IRC_IS_SCHEDULES_B IRC_REGULATORY_RESPONSES IRC_JA_EXTRA_INFO PER_ALL_ASSIGNMENTS_M",
            "candidates": "IRC_CANDIDATES IRC_CAND_PREFERENCES IRC_CAND_PREF_LOCATIONS IRC_CAND_DUP_CHECK_SUMMARY IRC_CAND_POOL_MEMBERS "
                          "IRC_POOLS_V IRC_PROSPECTS IRC_RF_REFERRALS IRC_SOURCE_TRACKING IRC_DIMENSION_DEF_B IRC_INTERACTIONS "
                          "IRC_BC_CAND_SCREENINGS IRC_BC_CAND_RESULTS IRC_ASMT_RESULTS IRC_TC_CAND_PKG_RESULTS IRC_AGENCIES IRC_AGENTS "
                          "IRC_CX_SITES_B IRC_CX_SITES_TL IRC_GEO_HIERARCHIES IRC_GEO_HIER_NODES IRC_REC_EVENTS_B IRC_CAMPAIGNS_B "
                          "IRC_CAND_EMAIL_ADDRESS_V IRC_CAND_PREFERRED_PHONE_V IRC_CANDIDATE_ADDRESS_V PER_ALL_PEOPLE_F "
                          "PER_PERSON_NAMES_F HRC_INTEGRATION_KEY_MAP",
        },
        "hdl": [("can-i-load-any-type-of-requisition-using-the-requisition-object.html",
                 "can-i-load-any-type-of-requisition-using-the-requisition-object.html"),
                ("overview-of-loading-candidates.html", "examples-of-loading-job-offers.html")],
    },
    "fusion-learning-mgmt": {
        "rest": {"hcm": {
            "records": [("learnerLearningRecords", r"^(?!(?:.*/child/){2})")],
            "assignments": "learningAssignments learningAssignmentProfiles learningCriteriaLists learningItemAudiences",
            "catalog": [("learningCourses", r"^(?!(?:.*/child/){3})"), ("learningPaths", r"^(?!(?:.*/child/){3})"),
                        ("learningSelfPacedItems", r"^(?!(?:.*/child/){3})"), ("learningEvents", r"^(?!(?:.*/child/){3})"),
                        ("learningContentItems", ""), ("learningCatalogProfiles", ""), ("learningClassrooms", ""),
                        ("learningInstructors", ""), ("learningTrainingSuppliers", ""), ("wlfClassificationMappings", ""),
                        ("wlfProviderSkillMappings", ""), ("wlfCalendarEventTemplates", "")],
        }},
        "tables": {
            "catalog": "WLF_LEARNING_ITEMS_F WLF_LEARNING_ITEMS_F_TL WLF_LEARNING_ITEMS_F_VL WLF_LI_COURSES_F WLF_LI_CLASSES_F WLF_LI_ACTIVITIES_F "
                       "WLF_LI_SPECIALIZATIONS_F WLF_LI_SECTIONS_F WLF_LI_HIERARCHIES_F WLF_LI_RELATIONS_F WLF_LI_COMMUNITIES_F "
                       "WLF_LI_ELEARNINGS_F WLF_LI_CONTENT_F WLF_LI_VIDEOS_F WLF_LI_OBSERVERS_F WLF_LI_ACCESS_GROUPS_F WLF_LI_AG_RELATIONS_F "
                       "WLF_LI_ADHOC_ITEMS_B WLF_LEARNING_PLANS_F WLF_ACCESS_PERMISSIONS_F WLF_RESOURCES_B WLF_INSTRUCTOR_RESOURCES "
                       "WLF_CM_CONTENTS_B WLF_PRICING_RULES_F WLF_PRICING_COMPONENTS_F",
            "records": "WLF_ASSIGNMENT_RECORDS_F WLF_ASSIGNMENT_TASKS_F WLF_ASSIGNMENT_DESTINATIONS_F WLF_ASSIGNMENT_RULES "
                       "WLF_EVENTS WLF_EVENT_ASSIGNMENTS_F WLF_EVENT_ATTEMPTS WLF_LMC_ATTEMPTS WLF_LMC_PERFORMANCES WLF_CERTIFICATES "
                       "WLF_PAY_TRANSACTIONS WLF_PLAN_RECORDS_F WLF_PERSON_GROUPS WLF_LEARN_COMPLETION_DETAILS_V WLF_ACTIVITY_STATUS_V "
                       "WLF_CLASS_ASSIGNMENT_RECORDS_F WLF_PH_DESTINATIONS_F PER_ALL_PEOPLE_F PER_PERSON_NAMES_F PER_ALL_ASSIGNMENTS_M "
                       "HRC_INTEGRATION_KEY_MAP",
        },
        "hdl": [("guidelines-for-loading-a-course-to-oracle-learning-using-coursev3.html",
                 "guidelines-for-loading-legacy-learning-items-to-oracle-learning.html")],
    },
}
