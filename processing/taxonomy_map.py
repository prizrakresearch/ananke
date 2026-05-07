"""
taxonomy_map.py — maps every XBRL element to its financial statement and group.

Derived from the BSE XBRL presentation viewer (SEBI Integrated Finance Ind-AS taxonomy).
Source: https://www.bseindia.com/XBRLFILES/IFIndasDuplicateUploadDocument/
        Integrated_Finance_Ind_As_500325_2442026225329_IFIndAs.html

Structure per entry:
    "ElementName": ("statement", "group", is_subtotal)

Statements : IS | BS | CF
IS groups  : Income | Expenses | ProfitCascade | OCI | ShareCapital | EPS | Ratios
BS groups  : NoncurrentAssets | CurrentAssets | Equity | NoncurrentLiabilities | CurrentLiabilities
CF groups  : OperatingActivities | InvestingActivities | FinancingActivities | CashReconciliation

Supplementary dicts (additive — do not change the 3-tuple above):
    PRESENTATION_ORDER  : element → int   (BSE template row order within each statement)
    TEMPLATE_GROUP      : element → str   (restructured group names matching BSE template sections;
                                           only elements whose group differs from TAXONOMY_MAP)
"""

TAXONOMY_MAP = {

    # INCOME STATEMENT

    # Income
    "RevenueFromOperations":                                                        ("IS", "Income",        False),
    "OtherIncome":                                                                  ("IS", "Income",        False),
    "Income":                                                                       ("IS", "Income",        True),   # Total Income

    # Expenses
    "CostOfMaterialsConsumed":                                                      ("IS", "Expenses",      False),
    "PurchasesOfStockInTrade":                                                      ("IS", "Expenses",      False),
    "ChangesInInventoriesOfFinishedGoodsWorkInProgressAndStockInTrade":             ("IS", "Expenses",      False),
    "EmployeeBenefitExpense":                                                       ("IS", "Expenses",      False),
    "FinanceCosts":                                                                 ("IS", "Expenses",      False),
    "DepreciationDepletionAndAmortisationExpense":                                  ("IS", "Expenses",      False),
    "OtherExpenses":                                                                ("IS", "Expenses",      False),
    "CostOfFinancialIndebtedness":                                                  ("IS", "Expenses",      False),
    "Expenses":                                                                     ("IS", "Expenses",      True),   # Total Expenses

    # Profit cascade
    "ProfitBeforeExceptionalItemsAndTax":                                           ("IS", "ProfitCascade", True),
    "ExceptionalItemsBeforeTax":                                                    ("IS", "ProfitCascade", False),
    "ProfitBeforeTax":                                                              ("IS", "ProfitCascade", True),
    "CurrentTax":                                                                   ("IS", "ProfitCascade", False),
    "DeferredTax":                                                                  ("IS", "ProfitCascade", False),
    "TaxExpense":                                                                   ("IS", "ProfitCascade", True),
    "NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement": ("IS", "ProfitCascade", False),
    "ProfitLossForPeriodFromContinuingOperations":                                  ("IS", "ProfitCascade", True),
    "ProfitLossFromDiscontinuedOperationsBeforeTax":                                ("IS", "ProfitCascade", False),
    "TaxExpenseOfDiscontinuedOperations":                                           ("IS", "ProfitCascade", False),
    "ProfitLossFromDiscontinuedOperationsAfterTax":                                 ("IS", "ProfitCascade", True),
    "ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod":   ("IS", "ProfitCascade", False),
    "ShareOfProfitAndLossFromPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": ("IS", "ProfitCascade", False),
    "ProfitLossForPeriod":                                                          ("IS", "ProfitCascade", True),
    "ProfitOrLossAttributableToOwnersOfParent":                                     ("IS", "ProfitCascade", False),
    "ProfitOrLossAttributableToNonControllingInterests":                            ("IS", "ProfitCascade", False),

    # Other Comprehensive Income (OCI)
    "AmountOfItemThatWillNotBeReclassifiedToProfitAndLoss":                         ("IS", "OCI",           False),
    "IncomeTaxRelatingToItemsThatWillNotBeReclassifiedToProfitOrLoss":              ("IS", "OCI",           False),
    "IncomeTaxRelatingToItmesThatWillNotBeReclassifiedToProfitOrLoss":              ("IS", "OCI",           False),  # typo variant in taxonomy
    "AmountOfItemThatWillBeReclassifiedToProfitAndLoss":                            ("IS", "OCI",           False),
    "IncomeTaxRelatingToItemsThatWillBeReclassifiedToProfitOrLoss":                 ("IS", "OCI",           False),
    "IncomeTaxRelatingToItmesThatWillBeReclassifiedToProfitOrLoss":                 ("IS", "OCI",           False),  # typo variant in taxonomy
    "OtherComprehensiveIncome":                                                     ("IS", "OCI",           False),
    "OtherComprehensiveIncomeNetOfTaxes":                                           ("IS", "OCI",           True),
    "ComprehensiveIncomeForThePeriod":                                              ("IS", "OCI",           True),
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParent":                  ("IS", "OCI",           False),
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParentNonControllingInterests": ("IS", "OCI",    False),

    # Share Capital
    "PaidUpValueOfEquityShareCapital":                                              ("IS", "ShareCapital",  False),
    "FaceValueOfEquityShareCapital":                                                ("IS", "ShareCapital",  False),
    "ReserveExcludingRevaluationReserves":                                          ("IS", "ShareCapital",  False),

    # Earnings Per Share
    "BasicEarningsLossPerShareFromContinuingOperations":                            ("IS", "EPS",           False),
    "DilutedEarningsLossPerShareFromContinuingOperations":                          ("IS", "EPS",           False),
    "BasicEarningsLossPerShareFromDiscontinuedOperations":                          ("IS", "EPS",           False),
    "DilutedEarningsLossPerShareFromDiscontinuedOperations":                        ("IS", "EPS",           False),
    "BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations":             ("IS", "EPS",           False),
    "DilutedEarningsLossPerShareFromContinuingAndDiscontinuedOperations":           ("IS", "EPS",           False),

    # Financial Ratios
    "DebtEquityRatio":                                                              ("IS", "Ratios",        False),
    "DebtServiceCoverageRatio":                                                     ("IS", "Ratios",        False),
    "InterestServiceCoverageRatio":                                                 ("IS", "Ratios",        False),


    # BALANCE SHEET

    # Non-Current Assets
    "PropertyPlantAndEquipment":                                                    ("BS", "NoncurrentAssets",    False),
    "CapitalWorkInProgress":                                                        ("BS", "NoncurrentAssets",    False),
    "InvestmentProperty":                                                           ("BS", "NoncurrentAssets",    False),
    "Goodwill":                                                                     ("BS", "NoncurrentAssets",    False),
    "OtherIntangibleAssets":                                                        ("BS", "NoncurrentAssets",    False),
    "IntangibleAssetsUnderDevelopment":                                             ("BS", "NoncurrentAssets",    False),
    "BiologicalAssetsOtherThanBearerPlants":                                        ("BS", "NoncurrentAssets",    False),
    "InvestmentsAccountedForUsingEquityMethod":                                     ("BS", "NoncurrentAssets",    False),
    "NoncurrentInvestments":                                                        ("BS", "NoncurrentAssets",    False),
    "TradeReceivablesNoncurrent":                                                   ("BS", "NoncurrentAssets",    False),
    "LoansNoncurrent":                                                              ("BS", "NoncurrentAssets",    False),
    "OtherNoncurrentFinancialAssets":                                               ("BS", "NoncurrentAssets",    False),
    "NoncurrentFinancialAssets":                                                    ("BS", "NoncurrentAssets",    True),
    "DeferredTaxAssetsNet":                                                         ("BS", "NoncurrentAssets",    False),
    "OtherNoncurrentAssets":                                                        ("BS", "NoncurrentAssets",    False),
    "RegulatoryDeferralAccountDebitBalancesAndRelatedDeferredTaxAssets":            ("BS", "NoncurrentAssets",    False),
    "NoncurrentAssets":                                                             ("BS", "NoncurrentAssets",    True),  # Total Non-Current Assets

    # Current Assets
    "Inventories":                                                                  ("BS", "CurrentAssets",       False),
    "CurrentInvestments":                                                           ("BS", "CurrentAssets",       False),
    "TradeReceivablesCurrent":                                                      ("BS", "CurrentAssets",       False),
    "CashAndCashEquivalents":                                                       ("BS", "CurrentAssets",       False),
    "BankBalanceOtherThanCashAndCashEquivalents":                                   ("BS", "CurrentAssets",       False),
    "LoansCurrent":                                                                 ("BS", "CurrentAssets",       False),
    "OtherCurrentFinancialAssets":                                                  ("BS", "CurrentAssets",       False),
    "CurrentFinancialAssets":                                                       ("BS", "CurrentAssets",       True),
    "CurrentTaxAssets":                                                             ("BS", "CurrentAssets",       False),
    "OtherCurrentAssets":                                                           ("BS", "CurrentAssets",       False),
    "CurrentAssets":                                                                ("BS", "CurrentAssets",       True),  # Total Current Assets
    "UnAllocableAssets":                                                            ("BS", "CurrentAssets",       False),
    "Assets":                                                                       ("BS", "CurrentAssets",       True),  # Total Assets

    # Equity
    "EquityShareCapital":                                                           ("BS", "Equity",              False),
    "OtherEquity":                                                                  ("BS", "Equity",              False),
    "EquityAttributableToOwnersOfParent":                                           ("BS", "Equity",              True),
    "NonControllingInterest":                                                       ("BS", "Equity",              False),
    "Equity":                                                                       ("BS", "Equity",              True),  # Total Equity

    # Non-Current Liabilities
    "BorrowingsNoncurrent":                                                         ("BS", "NoncurrentLiabilities", False),
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseNoncurrent":            ("BS", "NoncurrentLiabilities", False),
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseNoncurrent": ("BS", "NoncurrentLiabilities", False),
    "TradePayablesNoncurrent":                                                      ("BS", "NoncurrentLiabilities", False),
    "OtherNoncurrentFinancialLiabilities":                                          ("BS", "NoncurrentLiabilities", False),
    "NoncurrentFinancialLiabilities":                                               ("BS", "NoncurrentLiabilities", True),
    "ProvisionsNoncurrent":                                                         ("BS", "NoncurrentLiabilities", False),
    "DeferredTaxLiabilitiesNet":                                                    ("BS", "NoncurrentLiabilities", False),
    "DeferredGovernmentGrantsNoncurrent":                                           ("BS", "NoncurrentLiabilities", False),
    "OtherNoncurrentLiabilities":                                                   ("BS", "NoncurrentLiabilities", False),
    "RegulatoryDeferralAccountCreditBalancesAndRelatedDeferredTaxLiability":        ("BS", "NoncurrentLiabilities", False),
    "NoncurrentLiabilities":                                                        ("BS", "NoncurrentLiabilities", True),  # Total Non-Current Liabilities

    # Current Liabilities
    "BorrowingsCurrent":                                                            ("BS", "CurrentLiabilities",  False),
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseCurrent":               ("BS", "CurrentLiabilities",  False),
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseCurrent": ("BS", "CurrentLiabilities", False),
    "TradePayablesCurrent":                                                         ("BS", "CurrentLiabilities",  False),
    "OtherCurrentFinancialLiabilities":                                             ("BS", "CurrentLiabilities",  False),
    "CurrentFinancialLiabilities":                                                  ("BS", "CurrentLiabilities",  True),
    "OtherCurrentLiabilities":                                                      ("BS", "CurrentLiabilities",  False),
    "ProvisionsCurrent":                                                            ("BS", "CurrentLiabilities",  False),
    "CurrentTaxLiabilities":                                                        ("BS", "CurrentLiabilities",  False),
    "DeferredGovernmentGrantsCurrent":                                              ("BS", "CurrentLiabilities",  False),
    "CurrentLiabilities":                                                           ("BS", "CurrentLiabilities",  True),  # Total Current Liabilities
    "UnAllocableLiabilities":                                                       ("BS", "CurrentLiabilities",  False),
    "Liabilities":                                                                  ("BS", "CurrentLiabilities",  True),  # Total Liabilities
    "EquityAndLiabilities":                                                         ("BS", "CurrentLiabilities",  True),  # Total Equity & Liabilities


    # CASH FLOW STATEMENT

    # Operating Activities
    "CashFlowsFromUsedInOperations":                                                ("CF", "OperatingActivities",  True),
    "AdjustmentsForDepreciationAndAmortisationExpense":                             ("CF", "OperatingActivities",  False),
    "AdjustmentsForFinanceCosts":                                                   ("CF", "OperatingActivities",  False),
    "AdjustmentsForInterestIncome":                                                 ("CF", "OperatingActivities",  False),
    "AdjustmentsForDividendIncome":                                                 ("CF", "OperatingActivities",  False),
    "AdjustmentsForUnrealisedForeignExchangeLossesGains":                           ("CF", "OperatingActivities",  False),
    "AdjustmentsForFairValueGainsLosses":                                           ("CF", "OperatingActivities",  False),
    "AdjustmentsForImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss": ("CF", "OperatingActivities",  False),
    "AdjustmentsForSharebasedPayments":                                             ("CF", "OperatingActivities",  False),
    "AdjustmentsForUndistributedProfitsOfAssociates":                               ("CF", "OperatingActivities",  False),
    "AdjustmentsForDecreaseIncreaseInInventories":                                  ("CF", "OperatingActivities",  False),
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesCurrent":                      ("CF", "OperatingActivities",  False),
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesNoncurrent":                   ("CF", "OperatingActivities",  False),
    "AdjustmentsForIncreaseDecreaseInTradePayablesCurrent":                         ("CF", "OperatingActivities",  False),
    "AdjustmentsForIncreaseDecreaseInTradePayablesNoncurrent":                      ("CF", "OperatingActivities",  False),
    "AdjustmentsForDecreaseIncreaseInOtherCurrentAssets":                           ("CF", "OperatingActivities",  False),
    "AdjustmentsForDecreaseIncreaseInOtherNoncurrentAssets":                        ("CF", "OperatingActivities",  False),
    "AdjustmentsForIncreaseDecreaseInOtherCurrentLiabilities":                      ("CF", "OperatingActivities",  False),
    "AdjustmentsForIncreaseDecreaseInOtherNoncurrentLiabilities":                   ("CF", "OperatingActivities",  False),
    "AdjustmentsForOtherFinancialAssetsCurrent":                                    ("CF", "OperatingActivities",  False),
    "AdjustmentsForOtherFinancialAssetsNoncurrent":                                 ("CF", "OperatingActivities",  False),
    "AdjustmentsForOtherFinancialLiabilitiesCurrent":                               ("CF", "OperatingActivities",  False),
    "AdjustmentsForOtherFinancialLiabilitiesNoncurrent":                            ("CF", "OperatingActivities",  False),
    "AdjustmentsForProvisionsCurrent":                                              ("CF", "OperatingActivities",  False),
    "AdjustmentsForProvisionsNoncurrent":                                           ("CF", "OperatingActivities",  False),
    "AdjustmentsForOtherBankBalances":                                              ("CF", "OperatingActivities",  False),
    "AdjustmentsForReconcileProfitLoss":                                            ("CF", "OperatingActivities",  False),
    "OtherAdjustmentsToReconcileProfitLoss":                                        ("CF", "OperatingActivities",  False),
    "OtherAdjustmentsForNoncashItems":                                              ("CF", "OperatingActivities",  False),
    "OtherAdjustmentsForWhichCashEffectsAreInvestingOrFinancingCashFlow":           ("CF", "OperatingActivities",  False),
    "CashFlowsFromUsedInOperatingActivities":                                       ("CF", "OperatingActivities",  True),  # Net Cash from Operations

    # Investing Activities
    "ProceedsFromSalesOfIntangibleAssetsUnderDevelopment":                          ("CF", "InvestingActivities",  False),
    "PurchaseOfIntangibleAssetsUnderDevelopment":                                   ("CF", "InvestingActivities",  False),
    "CashPaymentForInvestmentInPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": ("CF", "InvestingActivities", False),
    "CashReceiptsFromShareOfProfitsOfPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": ("CF", "InvestingActivities", False),
    "CashFlowsFromUsedInInvestingActivities":                                       ("CF", "InvestingActivities",  True),  # Net Cash from Investing

    # Financing Activities
    "PaymentsFromChangesInOwnershipInterestsInSubsidiaries":                        ("CF", "FinancingActivities",  False),
    "ProceedsFromChangesInOwnershipInterestsInSubsidiaries":                        ("CF", "FinancingActivities",  False),
    "ProceedsFromExerciseOfStockOptions":                                           ("CF", "FinancingActivities",  False),
    "ProceedsFromIssuingOtherEquityInstruments":                                    ("CF", "FinancingActivities",  False),
    "PaymentsOfOtherEquityInstruments":                                             ("CF", "FinancingActivities",  False),
    "PaymentsToAcquireOrRedeemEntitysShares":                                       ("CF", "FinancingActivities",  False),
    "CashFlowsFromUsedInFinancingActivities":                                       ("CF", "FinancingActivities",  True),  # Net Cash from Financing

    # Cash Reconciliation
    "IncreaseDecreaseInCashAndCashEquivalentsBeforeEffectOfExchangeRateChanges":    ("CF", "CashReconciliation",   False),
    "EffectOfExchangeRateChangesOnCashAndCashEquivalents":                          ("CF", "CashReconciliation",   False),
    "IncreaseDecreaseInCashAndCashEquivalents":                                     ("CF", "CashReconciliation",   True),
    "CashAndCashEquivalentsCashFlowStatement":                                      ("CF", "CashReconciliation",   False),

    # Operating — classified variants
    "IncomeTaxesPaidRefundClassifiedAsOperatingActivities":                         ("CF", "OperatingActivities",  False),
    "InterestReceivedClassifiedAsOperatingActivities":                              ("CF", "OperatingActivities",  False),
    "InterestPaidClassifiedAsOperatingActivities":                                  ("CF", "OperatingActivities",  False),
    "DividendsReceivedClassifiedAsOperatingActivities":                             ("CF", "OperatingActivities",  False),
    "OtherInflowsOutflowsOfCashClassifiedAsOperatingActivities":                    ("CF", "OperatingActivities",  False),

    # Investing — classified variants
    "ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":  ("CF", "InvestingActivities",  False),
    "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":           ("CF", "InvestingActivities",  False),
    "ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities":           ("CF", "InvestingActivities",  False),
    "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities":                    ("CF", "InvestingActivities",  False),
    "ProceedsFromSalesOfInvestmentPropertyClassifiedAsInvestingActivities":         ("CF", "InvestingActivities",  False),
    "PurchaseOfInvestmentPropertyClassifiedAsInvestingActivities":                  ("CF", "InvestingActivities",  False),
    "ProceedsFromSalesOfGoodwillClassifiedAsInvestingActivities":                   ("CF", "InvestingActivities",  False),
    "PurchaseOfGoodwillClassifiedAsInvestingActivities":                            ("CF", "InvestingActivities",  False),
    "ProceedsFromSalesOfOtherLongTermAssetsClassifiedAsInvestingActivities":        ("CF", "InvestingActivities",  False),
    "PurchaseOfOtherLongTermAssetsClassifiedAsInvestingActivities":                 ("CF", "InvestingActivities",  False),
    "ProceedsFromBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities": ("CF", "InvestingActivities", False),
    "PurchaseOfBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities":   ("CF", "InvestingActivities", False),
    "OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities": ("CF", "InvestingActivities", False),
    "OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities":   ("CF", "InvestingActivities", False),
    "OtherCashReceiptsFromSalesOfInterestsInJointVenturesClassifiedAsInvestingActivities":               ("CF", "InvestingActivities", False),
    "OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities":                 ("CF", "InvestingActivities", False),
    "CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":        ("CF", "InvestingActivities",  False),
    "CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":      ("CF", "InvestingActivities", False),
    "CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities":          ("CF", "InvestingActivities", False),
    "CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities":     ("CF", "InvestingActivities", False),
    "CashPaymentsForFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": ("CF", "InvestingActivities", False),
    "CashReceiptsFromFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": ("CF", "InvestingActivities", False),
    "DividendsReceivedClassifiedAsInvestingActivities":                             ("CF", "InvestingActivities",  False),
    "InterestReceivedClassifiedAsInvestingActivities":                              ("CF", "InvestingActivities",  False),
    "IncomeTaxesPaidRefundClassifiedAsInvestingActivities":                         ("CF", "InvestingActivities",  False),
    "ProceedsFromGovernmentGrantsClassifiedAsInvestingActivities":                  ("CF", "InvestingActivities",  False),
    "OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities":                    ("CF", "InvestingActivities",  False),

    # Financing — classified variants
    "ProceedsFromBorrowingsClassifiedAsFinancingActivities":                        ("CF", "FinancingActivities",  False),
    "RepaymentsOfBorrowingsClassifiedAsFinancingActivities":                        ("CF", "FinancingActivities",  False),
    "ProceedsFromIssuingSharesClassifiedAsFinancingActivities":                     ("CF", "FinancingActivities",  False),
    "ProceedsFromIssuingDebenturesNotesBondsEtc":                                   ("CF", "FinancingActivities",  False),
    "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities":                    ("CF", "FinancingActivities",  False),
    "PaymentsOfFinanceLeaseLiabilitiesClassifiedAsFinancingActivities":             ("CF", "FinancingActivities",  False),
    "DividendsPaidClassifiedAsFinancingActivities":                                 ("CF", "FinancingActivities",  False),
    "InterestPaidClassifiedAsFinancingActivities":                                  ("CF", "FinancingActivities",  False),
    "IncomeTaxesPaidRefundClassifiedAsFinancingActivities":                         ("CF", "FinancingActivities",  False),
    "OtherInflowsOutflowsOfCashClassifiedAsFinancingActivities":                    ("CF", "FinancingActivities",  False),

    # BS — held-for-sale lines (edge cases)
    "NoncurrentAssetsClassifiedAsHeldForSale":                                      ("BS", "NoncurrentAssets",    False),
    "LiabilitiesDirectlyAssociatedWithAssetsInDisposalGroupClassifiedAsHeldForSale": ("BS", "CurrentLiabilities", False),

}


# Presentation order
# Integer position of each element within its statement, derived from the BSE
# XBRL HTML viewer (top-to-bottom reading order).  Used by the stitcher to sort
# rows in BSE presentation order instead of alphabetically within groups.

PRESENTATION_ORDER: dict[str, int] = {

    # IS
    "RevenueFromOperations":                                                          0,
    "OtherIncome":                                                                    1,
    "Income":                                                                         2,   # Total Income

    "CostOfMaterialsConsumed":                                                        3,
    "PurchasesOfStockInTrade":                                                        4,
    "ChangesInInventoriesOfFinishedGoodsWorkInProgressAndStockInTrade":               5,
    "EmployeeBenefitExpense":                                                         6,
    "FinanceCosts":                                                                   7,
    "DepreciationDepletionAndAmortisationExpense":                                    8,
    "OtherExpenses":                                                                  9,
    "CostOfFinancialIndebtedness":                                                    10,
    "Expenses":                                                                       11,  # Total Expenses

    "ProfitBeforeExceptionalItemsAndTax":                                             12,
    "ExceptionalItemsBeforeTax":                                                      13,
    "ProfitBeforeTax":                                                                14,
    "CurrentTax":                                                                     15,
    "DeferredTax":                                                                    16,
    "TaxExpense":                                                                     17,
    "NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement": 18,
    "ProfitLossForPeriodFromContinuingOperations":                                    19,
    "ProfitLossFromDiscontinuedOperationsBeforeTax":                                  20,
    "TaxExpenseOfDiscontinuedOperations":                                             21,
    "ProfitLossFromDiscontinuedOperationsAfterTax":                                   22,
    "ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod":     23,
    "ShareOfProfitAndLossFromPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": 24,
    "ProfitLossForPeriod":                                                            25,  # Total Profit
    "ProfitOrLossAttributableToOwnersOfParent":                                       26,
    "ProfitOrLossAttributableToNonControllingInterests":                              27,

    "AmountOfItemThatWillNotBeReclassifiedToProfitAndLoss":                           28,
    "IncomeTaxRelatingToItemsThatWillNotBeReclassifiedToProfitOrLoss":                29,
    "IncomeTaxRelatingToItmesThatWillNotBeReclassifiedToProfitOrLoss":                30,  # typo variant
    "AmountOfItemThatWillBeReclassifiedToProfitAndLoss":                              31,
    "IncomeTaxRelatingToItemsThatWillBeReclassifiedToProfitOrLoss":                   32,
    "IncomeTaxRelatingToItmesThatWillBeReclassifiedToProfitOrLoss":                   33,  # typo variant
    "OtherComprehensiveIncome":                                                       34,
    "OtherComprehensiveIncomeNetOfTaxes":                                             35,
    "ComprehensiveIncomeForThePeriod":                                                36,  # Total CI
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParent":                    37,
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParentNonControllingInterests": 38,

    "PaidUpValueOfEquityShareCapital":                                                39,
    "FaceValueOfEquityShareCapital":                                                  40,
    "ReserveExcludingRevaluationReserves":                                            41,

    "BasicEarningsLossPerShareFromContinuingOperations":                              42,
    "DilutedEarningsLossPerShareFromContinuingOperations":                            43,
    "BasicEarningsLossPerShareFromDiscontinuedOperations":                            44,
    "DilutedEarningsLossPerShareFromDiscontinuedOperations":                          45,
    "BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations":               46,
    "DilutedEarningsLossPerShareFromContinuingAndDiscontinuedOperations":             47,

    "DebtEquityRatio":                                                                48,
    "DebtServiceCoverageRatio":                                                       49,
    "InterestServiceCoverageRatio":                                                   50,

    # BS
    "PropertyPlantAndEquipment":                                                      0,
    "CapitalWorkInProgress":                                                          1,
    "InvestmentProperty":                                                             2,
    "Goodwill":                                                                       3,
    "OtherIntangibleAssets":                                                          4,
    "IntangibleAssetsUnderDevelopment":                                               5,
    "BiologicalAssetsOtherThanBearerPlants":                                          6,
    "InvestmentsAccountedForUsingEquityMethod":                                       7,
    "NoncurrentInvestments":                                                          8,
    "TradeReceivablesNoncurrent":                                                     9,
    "LoansNoncurrent":                                                                10,
    "OtherNoncurrentFinancialAssets":                                                 11,
    "NoncurrentFinancialAssets":                                                      12,  # subtotal
    "DeferredTaxAssetsNet":                                                           13,
    "OtherNoncurrentAssets":                                                          14,
    "NoncurrentAssetsClassifiedAsHeldForSale":                                        15,
    "RegulatoryDeferralAccountDebitBalancesAndRelatedDeferredTaxAssets":              16,
    "NoncurrentAssets":                                                               17,  # Total NCA

    "Inventories":                                                                    18,
    "CurrentInvestments":                                                             19,
    "TradeReceivablesCurrent":                                                        20,
    "CashAndCashEquivalents":                                                         21,
    "BankBalanceOtherThanCashAndCashEquivalents":                                     22,
    "LoansCurrent":                                                                   23,
    "OtherCurrentFinancialAssets":                                                    24,
    "CurrentFinancialAssets":                                                         25,  # subtotal
    "CurrentTaxAssets":                                                               26,
    "OtherCurrentAssets":                                                             27,
    "CurrentAssets":                                                                  28,  # Total CA
    "UnAllocableAssets":                                                              29,
    "Assets":                                                                         30,  # Total Assets

    "EquityShareCapital":                                                             31,
    "OtherEquity":                                                                    32,
    "EquityAttributableToOwnersOfParent":                                             33,  # subtotal
    "NonControllingInterest":                                                         34,
    "Equity":                                                                         35,  # Total Equity

    "BorrowingsNoncurrent":                                                           36,
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseNoncurrent":              37,
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseNoncurrent": 38,
    "TradePayablesNoncurrent":                                                        39,
    "OtherNoncurrentFinancialLiabilities":                                            40,
    "NoncurrentFinancialLiabilities":                                                 41,  # subtotal
    "ProvisionsNoncurrent":                                                           42,
    "DeferredTaxLiabilitiesNet":                                                      43,
    "DeferredGovernmentGrantsNoncurrent":                                             44,
    "OtherNoncurrentLiabilities":                                                     45,
    "RegulatoryDeferralAccountCreditBalancesAndRelatedDeferredTaxLiability":          46,
    "NoncurrentLiabilities":                                                          47,  # Total NCL

    "BorrowingsCurrent":                                                              48,
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseCurrent":                 49,
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseCurrent": 50,
    "TradePayablesCurrent":                                                           51,
    "OtherCurrentFinancialLiabilities":                                               52,
    "CurrentFinancialLiabilities":                                                    53,  # subtotal
    "OtherCurrentLiabilities":                                                        54,
    "ProvisionsCurrent":                                                              55,
    "CurrentTaxLiabilities":                                                          56,
    "DeferredGovernmentGrantsCurrent":                                                57,
    "CurrentLiabilities":                                                             58,  # Total CL
    "LiabilitiesDirectlyAssociatedWithAssetsInDisposalGroupClassifiedAsHeldForSale":  59,
    "UnAllocableLiabilities":                                                         60,
    "Liabilities":                                                                    61,  # Total Liabilities
    "EquityAndLiabilities":                                                           62,  # Total E&L

    # CF
    "AdjustmentsForFinanceCosts":                                                     0,
    "AdjustmentsForDepreciationAndAmortisationExpense":                               1,
    "AdjustmentsForImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss":   2,
    "AdjustmentsForDecreaseIncreaseInInventories":                                    3,
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesCurrent":                        4,
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesNoncurrent":                     5,
    "AdjustmentsForDecreaseIncreaseInOtherCurrentAssets":                             6,
    "AdjustmentsForDecreaseIncreaseInOtherNoncurrentAssets":                          7,
    "AdjustmentsForOtherFinancialAssetsNoncurrent":                                   8,
    "AdjustmentsForOtherFinancialAssetsCurrent":                                      9,
    "AdjustmentsForOtherBankBalances":                                                10,
    "AdjustmentsForIncreaseDecreaseInTradePayablesCurrent":                           11,
    "AdjustmentsForIncreaseDecreaseInTradePayablesNoncurrent":                        12,
    "AdjustmentsForIncreaseDecreaseInOtherCurrentLiabilities":                        13,
    "AdjustmentsForIncreaseDecreaseInOtherNoncurrentLiabilities":                     14,
    "AdjustmentsForProvisionsCurrent":                                                15,
    "AdjustmentsForProvisionsNoncurrent":                                             16,
    "AdjustmentsForOtherFinancialLiabilitiesCurrent":                                 17,
    "AdjustmentsForOtherFinancialLiabilitiesNoncurrent":                              18,
    "AdjustmentsForUnrealisedForeignExchangeLossesGains":                             19,
    "AdjustmentsForDividendIncome":                                                   20,
    "AdjustmentsForInterestIncome":                                                   21,
    "AdjustmentsForSharebasedPayments":                                               22,
    "AdjustmentsForFairValueGainsLosses":                                             23,
    "AdjustmentsForUndistributedProfitsOfAssociates":                                 24,
    "OtherAdjustmentsForWhichCashEffectsAreInvestingOrFinancingCashFlow":             25,
    "OtherAdjustmentsToReconcileProfitLoss":                                          26,
    "OtherAdjustmentsForNoncashItems":                                                27,
    "AdjustmentsForReconcileProfitLoss":                                              28,  # total adjustments
    "CashFlowsFromUsedInOperations":                                                  29,  # net cash before working cap
    "DividendsReceivedClassifiedAsOperatingActivities":                               30,
    "InterestPaidClassifiedAsOperatingActivities":                                    31,
    "InterestReceivedClassifiedAsOperatingActivities":                                32,
    "IncomeTaxesPaidRefundClassifiedAsOperatingActivities":                           33,
    "OtherInflowsOutflowsOfCashClassifiedAsOperatingActivities":                      34,
    "CashFlowsFromUsedInOperatingActivities":                                         35,  # Total Operating CF

    "CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities":      36,
    "CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities": 37,
    "OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities": 38,
    "OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities":  39,
    "OtherCashReceiptsFromSalesOfInterestsInJointVenturesClassifiedAsInvestingActivities":              40,
    "OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities":               41,
    "CashReceiptsFromShareOfProfitsOfPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": 42,
    "CashPaymentForInvestmentInPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships":       43,
    "ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":    44,
    "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":             45,
    "ProceedsFromSalesOfInvestmentPropertyClassifiedAsInvestingActivities":           46,
    "PurchaseOfInvestmentPropertyClassifiedAsInvestingActivities":                    47,
    "ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities":             48,
    "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities":                      49,
    "ProceedsFromSalesOfIntangibleAssetsUnderDevelopment":                            50,
    "PurchaseOfIntangibleAssetsUnderDevelopment":                                     51,
    "ProceedsFromSalesOfGoodwillClassifiedAsInvestingActivities":                     52,
    "PurchaseOfGoodwillClassifiedAsInvestingActivities":                              53,
    "ProceedsFromBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities":  54,
    "PurchaseOfBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities":    55,
    "ProceedsFromGovernmentGrantsClassifiedAsInvestingActivities":                    56,
    "ProceedsFromSalesOfOtherLongTermAssetsClassifiedAsInvestingActivities":          57,
    "PurchaseOfOtherLongTermAssetsClassifiedAsInvestingActivities":                   58,
    "CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":          59,
    "CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":      60,
    "CashPaymentsForFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": 61,
    "CashReceiptsFromFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": 62,
    "DividendsReceivedClassifiedAsInvestingActivities":                               63,
    "InterestReceivedClassifiedAsInvestingActivities":                                64,
    "IncomeTaxesPaidRefundClassifiedAsInvestingActivities":                           65,
    "OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities":                      66,
    "CashFlowsFromUsedInInvestingActivities":                                         67,  # Total Investing CF

    "ProceedsFromChangesInOwnershipInterestsInSubsidiaries":                          68,
    "PaymentsFromChangesInOwnershipInterestsInSubsidiaries":                          69,
    "ProceedsFromIssuingSharesClassifiedAsFinancingActivities":                       70,
    "ProceedsFromIssuingOtherEquityInstruments":                                      71,
    "PaymentsToAcquireOrRedeemEntitysShares":                                         72,
    "PaymentsOfOtherEquityInstruments":                                               73,
    "ProceedsFromExerciseOfStockOptions":                                             74,
    "ProceedsFromIssuingDebenturesNotesBondsEtc":                                     75,
    "ProceedsFromBorrowingsClassifiedAsFinancingActivities":                          76,
    "RepaymentsOfBorrowingsClassifiedAsFinancingActivities":                          77,
    "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities":                      78,
    "PaymentsOfFinanceLeaseLiabilitiesClassifiedAsFinancingActivities":               79,
    "DividendsPaidClassifiedAsFinancingActivities":                                   80,
    "InterestPaidClassifiedAsFinancingActivities":                                    81,
    "IncomeTaxesPaidRefundClassifiedAsFinancingActivities":                           82,
    "OtherInflowsOutflowsOfCashClassifiedAsFinancingActivities":                      83,
    "CashFlowsFromUsedInFinancingActivities":                                         84,  # Total Financing CF

    "IncreaseDecreaseInCashAndCashEquivalentsBeforeEffectOfExchangeRateChanges":      85,
    "EffectOfExchangeRateChangesOnCashAndCashEquivalents":                            86,
    "IncreaseDecreaseInCashAndCashEquivalents":                                       87,
    "CashAndCashEquivalentsCashFlowStatement":                                        88,
}


# Template group map
# Restructured group names matching BSE template sections.
# Only elements whose group NAME DIFFERS from TAXONOMY_MAP are listed here.
# Elements not listed fall back to their TAXONOMY_MAP group unchanged.
#
# IS group changes:
#   ProfitCascade → split into "Profit" (P&L cascade) and "Attribution" (who it belongs to)
#   OCI attribution lines → "Attribution"
#   Assets total / unallocable moved to "BSTotal" in BS
#
# BS group changes:
#   Assets / UnAllocableAssets → out of "CurrentAssets" → "BSTotal"
#   Liabilities / EquityAndLiabilities / UnAllocableLiabilities → out of "CurrentLiabilities" → "BSTotal"

TEMPLATE_GROUP: dict[str, str] = {

    # IS — ProfitCascade → "Profit"
    "ProfitBeforeExceptionalItemsAndTax":                                             "Profit",
    "ExceptionalItemsBeforeTax":                                                      "Profit",
    "ProfitBeforeTax":                                                                "Profit",
    "CurrentTax":                                                                     "Profit",
    "DeferredTax":                                                                    "Profit",
    "TaxExpense":                                                                     "Profit",
    "NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement": "Profit",
    "ProfitLossForPeriodFromContinuingOperations":                                    "Profit",
    "ProfitLossFromDiscontinuedOperationsBeforeTax":                                  "Profit",
    "TaxExpenseOfDiscontinuedOperations":                                             "Profit",
    "ProfitLossFromDiscontinuedOperationsAfterTax":                                   "Profit",
    "ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod":     "Profit",
    "ShareOfProfitAndLossFromPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": "Profit",
    "ProfitLossForPeriod":                                                            "Profit",

    # IS — ProfitCascade attribution lines → "Attribution"
    "ProfitOrLossAttributableToOwnersOfParent":                                       "Attribution",
    "ProfitOrLossAttributableToNonControllingInterests":                              "Attribution",

    # IS — OCI attribution lines → "Attribution"
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParent":                    "Attribution",
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParentNonControllingInterests": "Attribution",

    # BS — grand totals out of CurrentAssets → "BSTotal"
    "UnAllocableAssets":                                                              "BSTotal",
    "Assets":                                                                         "BSTotal",

    # BS — grand totals out of CurrentLiabilities → "BSTotal"
    "UnAllocableLiabilities":                                                         "BSTotal",
    "Liabilities":                                                                    "BSTotal",
    "EquityAndLiabilities":                                                           "BSTotal",
}


# Display labels
# Human-readable display name for each element.
# Line items not listed fall back to their XBRL element name unchanged.

DISPLAY_LABEL: dict[str, str] = {

    # IS — Income
    "RevenueFromOperations":                                                          "Revenue from Operations",
    "OtherIncome":                                                                    "Other Income",
    "Income":                                                                         "Total Income",

    # IS — Expenses
    "CostOfMaterialsConsumed":                                                        "Cost of Materials Consumed",
    "PurchasesOfStockInTrade":                                                        "Purchases of Stock-in-Trade",
    "ChangesInInventoriesOfFinishedGoodsWorkInProgressAndStockInTrade":               "Changes in Inventories",
    "EmployeeBenefitExpense":                                                         "Employee Benefit Expense",
    "FinanceCosts":                                                                   "Finance Costs",
    "DepreciationDepletionAndAmortisationExpense":                                    "Depreciation & Amortisation",
    "OtherExpenses":                                                                  "Other Expenses",
    "CostOfFinancialIndebtedness":                                                    "Cost of Financial Indebtedness",
    "Expenses":                                                                       "Total Expenses",

    # IS — Profit cascade
    "ProfitBeforeExceptionalItemsAndTax":                                             "Profit Before Exceptional Items & Tax",
    "ExceptionalItemsBeforeTax":                                                      "Exceptional Items",
    "ProfitBeforeTax":                                                                "Profit Before Tax",
    "CurrentTax":                                                                     "Current Tax",
    "DeferredTax":                                                                    "Deferred Tax",
    "TaxExpense":                                                                     "Total Tax Expense",
    "NetMovementInRegulatoryDeferralAccountBalancesRelatedToProfitOrLossAndTheRelatedDeferredTaxMovement": "Net Movement in Regulatory Deferral Accounts",
    "ProfitLossForPeriodFromContinuingOperations":                                    "Net Profit from Continuing Operations",
    "ProfitLossFromDiscontinuedOperationsBeforeTax":                                  "Profit from Discontinued Operations (Before Tax)",
    "TaxExpenseOfDiscontinuedOperations":                                             "Tax on Discontinued Operations",
    "ProfitLossFromDiscontinuedOperationsAfterTax":                                   "Net Profit from Discontinued Operations",
    "ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod":     "Share of Profit from Associates & JVs",
    "ShareOfProfitAndLossFromPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": "Share of Profit from Partnership Firms",
    "ProfitLossForPeriod":                                                            "Total Profit for Period",

    # IS — Attribution
    "ProfitOrLossAttributableToOwnersOfParent":                                       "Profit Attributable to Owners",
    "ProfitOrLossAttributableToNonControllingInterests":                              "Profit Attributable to Non-Controlling Interests",
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParent":                    "Comprehensive Income Attributable to Owners",
    "ComprehensiveIncomeForThePeriodAttributableToOwnersOfParentNonControllingInterests": "Comprehensive Income Attributable to NCI",

    # IS — OCI
    "AmountOfItemThatWillNotBeReclassifiedToProfitAndLoss":                           "Items Not to be Reclassified to P&L",
    "IncomeTaxRelatingToItemsThatWillNotBeReclassifiedToProfitOrLoss":                "Tax on Items Not Reclassified",
    "IncomeTaxRelatingToItmesThatWillNotBeReclassifiedToProfitOrLoss":                "Tax on Items Not Reclassified",
    "AmountOfItemThatWillBeReclassifiedToProfitAndLoss":                              "Items to be Reclassified to P&L",
    "IncomeTaxRelatingToItemsThatWillBeReclassifiedToProfitOrLoss":                   "Tax on Items to be Reclassified",
    "IncomeTaxRelatingToItmesThatWillBeReclassifiedToProfitOrLoss":                   "Tax on Items to be Reclassified",
    "OtherComprehensiveIncome":                                                       "Other Comprehensive Income",
    "OtherComprehensiveIncomeNetOfTaxes":                                             "Total OCI (Net of Tax)",
    "ComprehensiveIncomeForThePeriod":                                                "Total Comprehensive Income",

    # IS — Share Capital
    "PaidUpValueOfEquityShareCapital":                                                "Paid-Up Equity Share Capital",
    "FaceValueOfEquityShareCapital":                                                  "Face Value of Equity Share",
    "ReserveExcludingRevaluationReserves":                                            "Reserves (Excl. Revaluation)",

    # IS — EPS
    "BasicEarningsLossPerShareFromContinuingOperations":                              "Basic EPS — Continuing Operations",
    "DilutedEarningsLossPerShareFromContinuingOperations":                            "Diluted EPS — Continuing Operations",
    "BasicEarningsLossPerShareFromDiscontinuedOperations":                            "Basic EPS — Discontinued Operations",
    "DilutedEarningsLossPerShareFromDiscontinuedOperations":                          "Diluted EPS — Discontinued Operations",
    "BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations":               "Basic EPS (Total)",
    "DilutedEarningsLossPerShareFromContinuingAndDiscontinuedOperations":             "Diluted EPS (Total)",
    "BasicSharesOutstanding":                                                         "Basic Shares Outstanding",
    "DilutedSharesOutstanding":                                                       "Diluted Shares Outstanding",

    # BS — Non-Current Assets
    "PropertyPlantAndEquipment":                                                      "Property, Plant & Equipment",
    "CapitalWorkInProgress":                                                          "Capital Work-in-Progress",
    "InvestmentProperty":                                                             "Investment Property",
    "Goodwill":                                                                       "Goodwill",
    "OtherIntangibleAssets":                                                          "Other Intangible Assets",
    "IntangibleAssetsUnderDevelopment":                                               "Intangible Assets Under Development",
    "BiologicalAssetsOtherThanBearerPlants":                                          "Biological Assets",
    "InvestmentsAccountedForUsingEquityMethod":                                       "Investments (Equity Method)",
    "NoncurrentInvestments":                                                          "Non-Current Investments",
    "TradeReceivablesNoncurrent":                                                     "Trade Receivables (Non-Current)",
    "LoansNoncurrent":                                                                "Loans (Non-Current)",
    "OtherNoncurrentFinancialAssets":                                                 "Other Non-Current Financial Assets",
    "NoncurrentFinancialAssets":                                                      "Total Non-Current Financial Assets",
    "DeferredTaxAssetsNet":                                                           "Deferred Tax Assets (Net)",
    "OtherNoncurrentAssets":                                                          "Other Non-Current Assets",
    "NoncurrentAssetsClassifiedAsHeldForSale":                                        "Non-Current Assets Held for Sale",
    "RegulatoryDeferralAccountDebitBalancesAndRelatedDeferredTaxAssets":              "Regulatory Deferral Debit Balances",
    "NoncurrentAssets":                                                               "Total Non-Current Assets",

    # BS — Current Assets
    "Inventories":                                                                    "Inventories",
    "CurrentInvestments":                                                             "Current Investments",
    "TradeReceivablesCurrent":                                                        "Trade Receivables (Current)",
    "CashAndCashEquivalents":                                                         "Cash & Cash Equivalents",
    "BankBalanceOtherThanCashAndCashEquivalents":                                     "Other Bank Balances",
    "LoansCurrent":                                                                   "Loans (Current)",
    "OtherCurrentFinancialAssets":                                                    "Other Current Financial Assets",
    "CurrentFinancialAssets":                                                         "Total Current Financial Assets",
    "CurrentTaxAssets":                                                               "Current Tax Assets",
    "OtherCurrentAssets":                                                             "Other Current Assets",
    "CurrentAssets":                                                                  "Total Current Assets",
    "UnAllocableAssets":                                                              "Unallocable Assets",
    "Assets":                                                                         "Total Assets",

    # BS — Equity
    "EquityShareCapital":                                                             "Equity Share Capital",
    "OtherEquity":                                                                    "Other Equity",
    "EquityAttributableToOwnersOfParent":                                             "Total Equity Attributable to Owners",
    "NonControllingInterest":                                                         "Non-Controlling Interest",
    "Equity":                                                                         "Total Equity",

    # BS — Non-Current Liabilities
    "BorrowingsNoncurrent":                                                           "Borrowings (Non-Current)",
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseNoncurrent":              "MSME Dues (Non-Current)",
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseNoncurrent": "Other Creditor Dues (Non-Current)",
    "TradePayablesNoncurrent":                                                        "Trade Payables (Non-Current)",
    "OtherNoncurrentFinancialLiabilities":                                            "Other Non-Current Financial Liabilities",
    "NoncurrentFinancialLiabilities":                                                 "Total Non-Current Financial Liabilities",
    "ProvisionsNoncurrent":                                                           "Provisions (Non-Current)",
    "DeferredTaxLiabilitiesNet":                                                      "Deferred Tax Liabilities (Net)",
    "DeferredGovernmentGrantsNoncurrent":                                             "Deferred Govt Grants (Non-Current)",
    "OtherNoncurrentLiabilities":                                                     "Other Non-Current Liabilities",
    "RegulatoryDeferralAccountCreditBalancesAndRelatedDeferredTaxLiability":          "Regulatory Deferral Credit Balances",
    "NoncurrentLiabilities":                                                          "Total Non-Current Liabilities",

    # BS — Current Liabilities
    "BorrowingsCurrent":                                                              "Borrowings (Current)",
    "TotalOutstandingDuesOfMicroEnterpriseAndSmallEnterpriseCurrent":                 "MSME Dues (Current)",
    "TotalOutstandingDuesOfCreditorsOtherThanMicroEnterpriseAndSmallEnterpriseCurrent": "Other Creditor Dues (Current)",
    "TradePayablesCurrent":                                                           "Trade Payables (Current)",
    "OtherCurrentFinancialLiabilities":                                               "Other Current Financial Liabilities",
    "CurrentFinancialLiabilities":                                                    "Total Current Financial Liabilities",
    "OtherCurrentLiabilities":                                                        "Other Current Liabilities",
    "ProvisionsCurrent":                                                              "Provisions (Current)",
    "CurrentTaxLiabilities":                                                          "Current Tax Liabilities",
    "DeferredGovernmentGrantsCurrent":                                                "Deferred Govt Grants (Current)",
    "CurrentLiabilities":                                                             "Total Current Liabilities",
    "LiabilitiesDirectlyAssociatedWithAssetsInDisposalGroupClassifiedAsHeldForSale":  "Liabilities of Disposal Group",
    "UnAllocableLiabilities":                                                         "Unallocable Liabilities",
    "Liabilities":                                                                    "Total Liabilities",
    "EquityAndLiabilities":                                                           "Total Equity & Liabilities",

    # CF — Operating
    "AdjustmentsForFinanceCosts":                                                     "Add: Finance Costs",
    "AdjustmentsForDepreciationAndAmortisationExpense":                               "Add: Depreciation & Amortisation",
    "AdjustmentsForImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss":   "Add: Impairment Loss / (Reversal)",
    "AdjustmentsForDecreaseIncreaseInInventories":                                    "(Inc) / Dec in Inventories",
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesCurrent":                        "(Inc) / Dec in Trade Receivables (Current)",
    "AdjustmentsForDecreaseIncreaseInTradeReceivablesNoncurrent":                     "(Inc) / Dec in Trade Receivables (Non-Current)",
    "AdjustmentsForDecreaseIncreaseInOtherCurrentAssets":                             "(Inc) / Dec in Other Current Assets",
    "AdjustmentsForDecreaseIncreaseInOtherNoncurrentAssets":                          "(Inc) / Dec in Other Non-Current Assets",
    "AdjustmentsForOtherFinancialAssetsNoncurrent":                                   "(Inc) / Dec in Other Financial Assets (Non-Current)",
    "AdjustmentsForOtherFinancialAssetsCurrent":                                      "(Inc) / Dec in Other Financial Assets (Current)",
    "AdjustmentsForOtherBankBalances":                                                "(Inc) / Dec in Other Bank Balances",
    "AdjustmentsForIncreaseDecreaseInTradePayablesCurrent":                           "Inc / (Dec) in Trade Payables (Current)",
    "AdjustmentsForIncreaseDecreaseInTradePayablesNoncurrent":                        "Inc / (Dec) in Trade Payables (Non-Current)",
    "AdjustmentsForIncreaseDecreaseInOtherCurrentLiabilities":                        "Inc / (Dec) in Other Current Liabilities",
    "AdjustmentsForIncreaseDecreaseInOtherNoncurrentLiabilities":                     "Inc / (Dec) in Other Non-Current Liabilities",
    "AdjustmentsForProvisionsCurrent":                                                "Inc / (Dec) in Provisions (Current)",
    "AdjustmentsForProvisionsNoncurrent":                                             "Inc / (Dec) in Provisions (Non-Current)",
    "AdjustmentsForOtherFinancialLiabilitiesCurrent":                                 "Inc / (Dec) in Other Financial Liabilities (Current)",
    "AdjustmentsForOtherFinancialLiabilitiesNoncurrent":                              "Inc / (Dec) in Other Financial Liabilities (Non-Current)",
    "AdjustmentsForUnrealisedForeignExchangeLossesGains":                             "Unrealised FX (Gains) / Losses",
    "AdjustmentsForDividendIncome":                                                   "Less: Dividend Income",
    "AdjustmentsForInterestIncome":                                                   "Less: Interest Income",
    "AdjustmentsForSharebasedPayments":                                               "Share-Based Payments",
    "AdjustmentsForFairValueGainsLosses":                                             "Fair Value (Gains) / Losses",
    "AdjustmentsForUndistributedProfitsOfAssociates":                                 "Undistributed Profits of Associates",
    "OtherAdjustmentsForWhichCashEffectsAreInvestingOrFinancingCashFlow":             "Other Adjustments (Investing / Financing)",
    "OtherAdjustmentsToReconcileProfitLoss":                                          "Other Adjustments",
    "OtherAdjustmentsForNoncashItems":                                                "Other Non-Cash Adjustments",
    "AdjustmentsForReconcileProfitLoss":                                              "Total Adjustments",
    "CashFlowsFromUsedInOperations":                                                  "Net Cash from Operations (before tax & interest)",
    "DividendsReceivedClassifiedAsOperatingActivities":                               "Dividends Received",
    "InterestPaidClassifiedAsOperatingActivities":                                    "Interest Paid",
    "InterestReceivedClassifiedAsOperatingActivities":                                "Interest Received",
    "IncomeTaxesPaidRefundClassifiedAsOperatingActivities":                           "Income Tax Paid / (Refund)",
    "OtherInflowsOutflowsOfCashClassifiedAsOperatingActivities":                      "Other Operating Cash Flows",
    "CashFlowsFromUsedInOperatingActivities":                                         "Total Cash Flow from Operating Activities",

    # CF — Investing
    "CashFlowsFromLosingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities":      "Proceeds from Loss of Control of Subsidiaries",
    "CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities": "Cash Used in Acquiring Subsidiaries",
    "OtherCashReceiptsFromSalesOfEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities": "Proceeds from Sale of Equity / Debt Instruments",
    "OtherCashPaymentsToAcquireEquityOrDebtInstrumentsOfOtherEntitiesClassifiedAsInvestingActivities":  "Purchase of Equity / Debt Instruments",
    "OtherCashReceiptsFromSalesOfInterestsInJointVenturesClassifiedAsInvestingActivities":              "Proceeds from Sale of JV Interests",
    "OtherCashPaymentsToAcquireInterestsInJointVenturesClassifiedAsInvestingActivities":               "Purchase of JV Interests",
    "CashReceiptsFromShareOfProfitsOfPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships": "Share of Profits from Partnerships",
    "CashPaymentForInvestmentInPartnershipFirmOrAssociationOfPersonsOrLimitedLiabilityPartnerships":       "Investment in Partnerships",
    "ProceedsFromSalesOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":    "Proceeds from Sale of PPE",
    "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities":             "Purchase of PPE",
    "ProceedsFromSalesOfInvestmentPropertyClassifiedAsInvestingActivities":           "Proceeds from Sale of Investment Property",
    "PurchaseOfInvestmentPropertyClassifiedAsInvestingActivities":                    "Purchase of Investment Property",
    "ProceedsFromSalesOfIntangibleAssetsClassifiedAsInvestingActivities":             "Proceeds from Sale of Intangible Assets",
    "PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities":                      "Purchase of Intangible Assets",
    "ProceedsFromSalesOfIntangibleAssetsUnderDevelopment":                            "Proceeds from Sale of Intangibles Under Development",
    "PurchaseOfIntangibleAssetsUnderDevelopment":                                     "Purchase of Intangibles Under Development",
    "ProceedsFromSalesOfGoodwillClassifiedAsInvestingActivities":                     "Proceeds from Sale of Goodwill",
    "PurchaseOfGoodwillClassifiedAsInvestingActivities":                              "Purchase of Goodwill",
    "ProceedsFromBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities":  "Proceeds from Biological Assets",
    "PurchaseOfBiologicalAssetsOtherThanBearerPlantsClassifiedAsInvestingActivities":    "Purchase of Biological Assets",
    "ProceedsFromGovernmentGrantsClassifiedAsInvestingActivities":                    "Govt Grants Received",
    "ProceedsFromSalesOfOtherLongTermAssetsClassifiedAsInvestingActivities":          "Proceeds from Sale of Other Long-Term Assets",
    "PurchaseOfOtherLongTermAssetsClassifiedAsInvestingActivities":                   "Purchase of Other Long-Term Assets",
    "CashAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":          "Loans & Advances Made",
    "CashReceiptsFromRepaymentOfAdvancesAndLoansMadeToOtherPartiesClassifiedAsInvestingActivities":      "Repayment of Loans & Advances",
    "CashPaymentsForFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": "Payments for Derivatives",
    "CashReceiptsFromFutureContractsForwardContractsOptionContractsAndSwapContractsClassifiedAsInvestingActivities": "Receipts from Derivatives",
    "DividendsReceivedClassifiedAsInvestingActivities":                               "Dividends Received",
    "InterestReceivedClassifiedAsInvestingActivities":                                "Interest Received",
    "IncomeTaxesPaidRefundClassifiedAsInvestingActivities":                           "Income Tax Paid / (Refund)",
    "OtherInflowsOutflowsOfCashClassifiedAsInvestingActivities":                      "Other Investing Cash Flows",
    "CashFlowsFromUsedInInvestingActivities":                                         "Total Cash Flow from Investing Activities",

    # CF — Financing
    "ProceedsFromChangesInOwnershipInterestsInSubsidiaries":                          "Proceeds from Changes in Subsidiary Ownership",
    "PaymentsFromChangesInOwnershipInterestsInSubsidiaries":                          "Payments for Changes in Subsidiary Ownership",
    "ProceedsFromIssuingSharesClassifiedAsFinancingActivities":                       "Proceeds from Issue of Shares",
    "ProceedsFromIssuingOtherEquityInstruments":                                      "Proceeds from Other Equity Instruments",
    "PaymentsToAcquireOrRedeemEntitysShares":                                         "Buyback of Shares",
    "PaymentsOfOtherEquityInstruments":                                               "Payments for Other Equity Instruments",
    "ProceedsFromExerciseOfStockOptions":                                             "Proceeds from Exercise of Stock Options",
    "ProceedsFromIssuingDebenturesNotesBondsEtc":                                     "Proceeds from Debentures / Bonds",
    "ProceedsFromBorrowingsClassifiedAsFinancingActivities":                          "Proceeds from Borrowings",
    "RepaymentsOfBorrowingsClassifiedAsFinancingActivities":                          "Repayment of Borrowings",
    "PaymentsOfLeaseLiabilitiesClassifiedAsFinancingActivities":                      "Payment of Lease Liabilities",
    "PaymentsOfFinanceLeaseLiabilitiesClassifiedAsFinancingActivities":               "Payment of Finance Lease Liabilities",
    "DividendsPaidClassifiedAsFinancingActivities":                                   "Dividends Paid",
    "InterestPaidClassifiedAsFinancingActivities":                                    "Interest Paid",
    "IncomeTaxesPaidRefundClassifiedAsFinancingActivities":                           "Income Tax Paid / (Refund)",
    "OtherInflowsOutflowsOfCashClassifiedAsFinancingActivities":                      "Other Financing Cash Flows",
    "CashFlowsFromUsedInFinancingActivities":                                         "Total Cash Flow from Financing Activities",

    # CF — Cash Position
    "IncreaseDecreaseInCashAndCashEquivalentsBeforeEffectOfExchangeRateChanges":      "Net Change in Cash (Before FX Effect)",
    "EffectOfExchangeRateChangesOnCashAndCashEquivalents":                            "Effect of Exchange Rate Changes",
    "IncreaseDecreaseInCashAndCashEquivalents":                                       "Net Change in Cash & Cash Equivalents",
    "CashAndCashEquivalentsCashFlowStatement":                                        "Cash & Cash Equivalents (Opening / Closing)",
}


def lookup(element: str) -> tuple[str, str, bool] | None:
    """
    Returns (statement, group, is_subtotal) for a given element name.
    Returns None if the element is not in the taxonomy map (metadata, RPT, segment, etc.).
    """
    return TAXONOMY_MAP.get(element)


def classify_df(df) -> "pd.DataFrame":
    """
    Add 'statement', 'group', 'is_subtotal' columns to a DataFrame that has an 'element' column.
    Rows not in the taxonomy map get None for all three.
    """
    import pandas as pd

    mapping = df["element"].map(TAXONOMY_MAP)
    df = df.copy()
    df["statement"]   = mapping.map(lambda x: x[0] if isinstance(x, tuple) else None)
    df["group"]       = mapping.map(lambda x: x[1] if isinstance(x, tuple) else None)
    df["is_subtotal"] = mapping.map(lambda x: x[2] if isinstance(x, tuple) else None)
    return df
