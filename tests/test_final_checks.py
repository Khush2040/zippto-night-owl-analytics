from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

def test_cleaned_order_ids_are_unique():
    orders = pd.read_csv(DATA / "orders_cleaned.csv")
    assert orders["order_id"].is_unique

def test_delivered_count():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert len(orders) == 316981

def test_delivered_records_have_valid_gmv():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert orders["gmv"].notna().all()
    assert (orders["gmv"] > 0).all()

def test_delivered_timestamps_exist():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert orders["created_at_ist"].notna().all()

def test_refunds_have_parent_ids():
    refunds = pd.read_csv(DATA / "refunds.csv")
    assert refunds["parent_order_id"].notna().all()
    assert (refunds["gmv"] < 0).all()

def test_night_definition():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    expected = orders["hour_ist"].astype(int).isin([0, 1, 2, 3])
    actual = orders["is_night"].astype(str).str.lower().isin(["true", "1"])
    assert (expected == actual).all()
