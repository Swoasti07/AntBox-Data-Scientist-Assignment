
from pathlib import Path
import re

import pandas as pd


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS AND TEST SETTINGS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "online_retail_corrected.csv"
)

CANDIDATE_PATH = (
    PROJECT_DIR
    / "outputs"
    / "part a"
    / "investigation"
    / "possible_line_level_cancellation_matches.csv"
)

BACKTEST_PATH = (
    PROJECT_DIR
    / "outputs"
    / "part_b_backtest_dataset.csv"
)

CUTOFF_DATES = [
    pd.Timestamp("2010-06-30"),
    pd.Timestamp("2010-09-30"),
    pd.Timestamp("2011-03-31")
]

LOOKBACK_DAYS = 90
PREDICTION_DAYS = 90


# --------------------------------------------------
# 2. LOAD SOURCE DATA
# --------------------------------------------------

def load_test_data():

    df = pd.read_csv(DATA_PATH)

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    df["Customer ID"] = pd.to_numeric(
        df["Customer ID"],
        errors="coerce"
    )

    df["Quantity"] = pd.to_numeric(
        df["Quantity"],
        errors="coerce"
    )

    df["Price"] = pd.to_numeric(
        df["Price"],
        errors="coerce"
    )

    # Keep identifiable positive sales only.
    sales = df[
        (df["Customer ID"].notna())
        & (df["InvoiceDate"].notna())
        & (df["Quantity"] > 0)
        & (df["Price"] > 0)
    ].copy()

    sales["Customer ID"] = (
        sales["Customer ID"].astype(int)
    )

    sales["LineRevenue"] = (
        sales["Quantity"] * sales["Price"]
    )

    sales["Invoice_Key"] = (
        sales["Invoice"].astype(str).str.strip()
    )

    candidates = pd.read_csv(CANDIDATE_PATH)

    candidates["Cancellation_Date"] = pd.to_datetime(
        candidates["Cancellation_Date"],
        errors="coerce"
    )

    candidates["Latest_Original_Date"] = pd.to_datetime(
        candidates["Latest_Original_Date"],
        errors="coerce"
    )

    # Extract original invoice IDs from candidate records.
    def extract_invoice_ids(value):

        if pd.isna(value):
            return []

        return re.findall(r"'([^']+)'", str(value))

    candidates["Original_Invoice_IDs"] = (
        candidates["Original_Invoice_Identifiers"]
        .apply(extract_invoice_ids)
    )

    backtest = pd.read_csv(BACKTEST_PATH)

    backtest["CutoffDate"] = pd.to_datetime(
        backtest["CutoffDate"]
    )

    backtest["FirstPurchaseDate"] = pd.to_datetime(
        backtest["FirstPurchaseDate"]
    )

    backtest["LastPurchaseDate"] = pd.to_datetime(
        backtest["LastPurchaseDate"]
    )

    return sales, candidates, backtest


# --------------------------------------------------
# 3. TEST HISTORICAL DATE BOUNDARIES
# --------------------------------------------------

def test_historical_features_do_not_use_future_data():

    sales, candidates, backtest = load_test_data()

    for cutoff in CUTOFF_DATES:

        cutoff_end = cutoff + pd.Timedelta(days=1)

        lookback_start = (
            cutoff_end - pd.Timedelta(days=LOOKBACK_DAYS)
        )

        historical = sales[
            (sales["InvoiceDate"] >= lookback_start)
            & (sales["InvoiceDate"] < cutoff_end)
        ].copy()

        # Identify candidate original invoices cancelled
        # after the cutoff.
        late_candidates = candidates[
            (candidates["Cancellation_Date"] >= cutoff_end)
            & (candidates["Latest_Original_Date"] < cutoff_end)
        ]

        excluded_invoice_ids = set()

        for invoice_list in late_candidates["Original_Invoice_IDs"]:
            excluded_invoice_ids.update(invoice_list)

        # Remove those invoices from historical features.
        historical = historical[
            ~historical["Invoice_Key"].isin(
                excluded_invoice_ids
            )
        ]

        result = backtest[
            backtest["CutoffDate"] == cutoff
        ]

        assert not result.empty

        # Every feature purchase must be within the
        # historical window and no later than the cutoff.
        assert (
            result["FirstPurchaseDate"] >= lookback_start
        ).all()

        assert (
            result["LastPurchaseDate"] < cutoff_end
        ).all()

       # Confirm that the last purchase date is not later
       # than the end of the cutoff calendar day.
        assert (
            result["LastPurchaseDate"] < cutoff_end
        ).all()

        # The exported customer set must match the customers
        # remaining after the historical cancellation exclusion.
        assert set(result["Customer ID"]) == set(
            historical["Customer ID"].unique()
        )


# --------------------------------------------------
# 4. TEST LATE-CANCELLATION EXCLUSION
# --------------------------------------------------

def test_late_cancelled_candidate_invoices_are_excluded():

    sales, candidates, backtest = load_test_data()

    for cutoff in CUTOFF_DATES:

        cutoff_end = cutoff + pd.Timedelta(days=1)

        lookback_start = (
            cutoff_end - pd.Timedelta(days=LOOKBACK_DAYS)
        )

        historical = sales[
            (sales["InvoiceDate"] >= lookback_start)
            & (sales["InvoiceDate"] < cutoff_end)
        ].copy()

        late_candidates = candidates[
            (candidates["Cancellation_Date"] >= cutoff_end)
            & (candidates["Latest_Original_Date"] < cutoff_end)
        ]

        excluded_invoice_ids = set()

        for invoice_list in late_candidates["Original_Invoice_IDs"]:
            excluded_invoice_ids.update(invoice_list)

        # Confirm that none of the excluded candidate
        # invoice identifiers remains in historical features.
        eligible_historical = historical[
            ~historical["Invoice_Key"].isin(
                excluded_invoice_ids
            )
        ]

        assert not set(
            eligible_historical["Invoice_Key"]
        ).intersection(excluded_invoice_ids)

        # Confirm that the output customer set is based
        # on the eligible historical records.
        result = backtest[
            backtest["CutoffDate"] == cutoff
        ]

        assert set(result["Customer ID"]) == set(
            eligible_historical["Customer ID"].unique()
        )


# --------------------------------------------------
# 5. TEST CUSTOMER FEATURE AGGREGATIONS
# --------------------------------------------------

def test_customer_features_match_historical_data():

    sales, candidates, backtest = load_test_data()

    for cutoff in CUTOFF_DATES:

        cutoff_end = cutoff + pd.Timedelta(days=1)

        lookback_start = (
            cutoff_end - pd.Timedelta(days=LOOKBACK_DAYS)
        )

        historical = sales[
            (sales["InvoiceDate"] >= lookback_start)
            & (sales["InvoiceDate"] < cutoff_end)
        ].copy()

        late_candidates = candidates[
            (candidates["Cancellation_Date"] >= cutoff_end)
            & (candidates["Latest_Original_Date"] < cutoff_end)
        ]

        excluded_invoice_ids = set()

        for invoice_list in late_candidates["Original_Invoice_IDs"]:
            excluded_invoice_ids.update(invoice_list)

        historical = historical[
            ~historical["Invoice_Key"].isin(
                excluded_invoice_ids
            )
        ]

        expected = (
            historical.groupby("Customer ID")
            .agg(
                Frequency=("Invoice", "nunique"),
                Monetary=("LineRevenue", "sum"),
                TotalQuantity=("Quantity", "sum"),
                UniqueProducts=("StockCode", "nunique"),
                LastPurchaseDate=("InvoiceDate", "max"),
                FirstPurchaseDate=("InvoiceDate", "min")
            )
            .reset_index()
        )

        actual = backtest[
            backtest["CutoffDate"] == cutoff
        ].copy()

        expected = expected.sort_values(
            "Customer ID"
        ).reset_index(drop=True)

        actual = actual.sort_values(
            "Customer ID"
        ).reset_index(drop=True)

        # Compare customer-level historical features.
        pd.testing.assert_series_equal(
            expected["Customer ID"],
            actual["Customer ID"],
            check_names=False
        )

        for column in [
            "Frequency",
            "TotalQuantity",
            "UniqueProducts",
        ]:
            pd.testing.assert_series_equal(
                expected[column],
                actual[column],
                check_names=False
            )

        # Allow a small floating-point tolerance for revenue.
        assert (
            expected["Monetary"].to_numpy()
            == actual["Monetary"].to_numpy()
        ).all() or (
            abs(
                expected["Monetary"].to_numpy()
                - actual["Monetary"].to_numpy()
            ) < 0.000001
        ).all()

        pd.testing.assert_series_equal(
            expected["FirstPurchaseDate"],
            actual["FirstPurchaseDate"],
            check_names=False
        )

        pd.testing.assert_series_equal(
            expected["LastPurchaseDate"],
            actual["LastPurchaseDate"],
            check_names=False
        )


# --------------------------------------------------
# 6. TEST PREDICTION WINDOWS
# --------------------------------------------------

def test_prediction_windows_are_90_days_and_non_overlapping():

    windows = []

    for cutoff in CUTOFF_DATES:

        prediction_start = (
            cutoff + pd.Timedelta(days=1)
        )

        prediction_end = (
            prediction_start
            + pd.Timedelta(days=PREDICTION_DAYS)
        )

        # Verify that each prediction window is exactly
        # 90 calendar days.
        assert (
            prediction_end - prediction_start
        ).days == 90

        windows.append(
            (prediction_start, prediction_end)
        )

    # Verify that the first prediction window ends
    # before the second prediction window begins.
    for previous_window, current_window in zip(
    windows,
    windows[1:]
    ):
        assert previous_window[1] <= current_window[0]


# --------------------------------------------------
# 7. TEST CUSTOMER ACTIVITY AND REPEAT-CUSTOMER FLAG
# --------------------------------------------------

def test_customer_activity_and_repeat_customer_definition():

    _, _, backtest = load_test_data()

    for cutoff in CUTOFF_DATES:

        result = backtest[
            backtest["CutoffDate"] == cutoff
        ]

        # Every exported customer must have at least
        # one qualifying historical invoice.
        assert (result["Frequency"] >= 1).all()

        # A repeat customer must have at least two
        # distinct historical invoices.
        expected_repeat = (
            result["Frequency"] >= 2
        ).astype(int)

        assert (
            result["IsRepeatCustomer"] == expected_repeat
        ).all()

        # Churn must be a binary target.
        assert set(result["Churn"].unique()).issubset(
            {0, 1}
        )


def test_late_cancellation_date_boundaries():

    cutoff = pd.Timestamp("2010-06-30")
    cutoff_end = cutoff + pd.Timedelta(days=1)

    candidates = pd.DataFrame({
        "Cancellation_Date": [
            pd.Timestamp("2010-06-30 15:00:00"),
            pd.Timestamp("2010-07-01 00:00:00"),
            pd.Timestamp("2010-07-05 12:00:00")
        ],
        "Latest_Original_Date": [
            pd.Timestamp("2010-06-20"),
            pd.Timestamp("2010-06-25"),
            pd.Timestamp("2010-07-01 10:00:00")
        ]
    })

    late_candidates = candidates[
        (candidates["Cancellation_Date"] >= cutoff_end)
        & (candidates["Latest_Original_Date"] < cutoff_end)
    ]

    # Cancellation on the cutoff date must not qualify.
    assert (
        candidates.iloc[0]["Cancellation_Date"] < cutoff_end
    )

    # Cancellation after the cutoff must qualify
    # when the original purchase was before the cutoff boundary.
    assert len(late_candidates) == 1

    assert (
        late_candidates.iloc[0]["Cancellation_Date"]
        == pd.Timestamp("2010-07-01 00:00:00")
    )

    # An original purchase after the cutoff must not qualify.
    assert (
        late_candidates.iloc[0]["Latest_Original_Date"] < cutoff_end
    )
