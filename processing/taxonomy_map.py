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
"""

TAXONOMY_MAP = {

    # ── INCOME STATEMENT ─────────────────────────────────────────────────────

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


    # ── BALANCE SHEET ────────────────────────────────────────────────────────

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


    # ── CASH FLOW STATEMENT ──────────────────────────────────────────────────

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
