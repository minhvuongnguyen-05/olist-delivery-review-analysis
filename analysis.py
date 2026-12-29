import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIG, TAB = ROOT / "outputs" / "figures", ROOT / "outputs" / "tables"
FIG.mkdir(parents=True, exist_ok=True); TAB.mkdir(parents=True, exist_ok=True)
r = lambda n, **k: pd.read_csv(DATA / n, **k)
o = r("olist_orders_dataset.csv")
for c in [c for c in o.columns if "date" in c or "timestamp" in c or c.endswith("_at")]:
    o[c] = pd.to_datetime(o[c])
cus = r("olist_customers_dataset.csv"); it = r("olist_order_items_dataset.csv")
pay = r("olist_order_payments_dataset.csv"); rv = r("olist_order_reviews_dataset.csv", parse_dates=["review_creation_date","review_answer_timestamp"])
prd = r("olist_products_dataset.csv"); tr = r("product_category_name_translation.csv", encoding="utf-8-sig")
o = o.merge(cus[["customer_id","customer_unique_id","customer_state"]], on="customer_id", how="left", validate="1:1")
win = o[(o.order_purchase_timestamp >= "2017-01-01") & (o.order_purchase_timestamp < "2018-09-01")].copy()

print("== KIỂM TRA DỮ LIỆU (toàn bộ / trong kỳ)")
for name, d in [("toàn bộ", o), ("trong kỳ", win)]:
    x = rv[rv.order_id.isin(d.order_id)]
    n = x.groupby("order_id").size()
    u = x.merge(d[["order_id","customer_unique_id"]], on="order_id").groupby("customer_unique_id").agg(n=("review_id","size"), orders=("order_id","nunique"))
    print(f"-- {name}: {len(d)} đơn, {len(x)} review")
    print(" dòng trùng hoàn toàn:", x.duplicated().sum())
    print(" đơn có >1 review:", (n>1).sum(), "| dòng dư:", (n-1).clip(lower=0).sum())
    print(" review_id lặp:", (x.review_id.value_counts()>1).sum())
    print(" người mua có >1 review:", (u.n>1).sum(), "| trong đó từ >1 đơn:", (u.orders>1).sum())
    for lab, t in [("không có sản phẩm", it), ("không có thanh toán", pay), ("không có review", rv)]:
        m = d[~d.order_id.isin(t.order_id)]
        print(f" đơn {lab}: {len(m)}", m.order_status.value_counts().to_dict() if lab!="không có review" else "")

# Cờ lỗi logic (chỉ đánh dấu, không xoá)
o["loi_carrier_truoc_duyet"] = o.order_delivered_carrier_date < o.order_approved_at
o["loi_khach_truoc_carrier"] = o.order_delivered_customer_date < o.order_delivered_carrier_date
win = o.loc[win.index].copy()
print("== LỖI LOGIC")
for c in ["loi_carrier_truoc_duyet","loi_khach_truoc_carrier"]:
    print(c, "toàn bộ:", o[c].sum(), "| trong kỳ:", win[c].sum(), "| trong kỳ & delivered:", win.loc[win.order_status=="delivered", c].sum())
o[o.loi_carrier_truoc_duyet | o.loi_khach_truoc_carrier].to_csv(TAB/"don_loi_logic.csv", index=False)

# Biểu đồ đơn theo tháng
m = win.order_purchase_timestamp.dt.to_period("M")
mon = pd.DataFrame({"Tất cả đơn": win.groupby(m).size(), "Đơn delivered": win[win.order_status=="delivered"].groupby(m).size()})
print(mon.to_string())
ax = mon.plot(marker="o", figsize=(11,4.5), title="Số đơn theo tháng đặt hàng (01/2017 – 08/2018)")
ax.set_xlabel("Tháng"); ax.set_ylabel("Số đơn"); ax.set_ylim(0); plt.tight_layout(); plt.savefig(FIG/"don_theo_thang.png", dpi=130); plt.close()

# Bảng mức đơn hàng cho đơn delivered
d = win[(win.order_status=="delivered") & win.order_delivered_customer_date.notna()].copy()
print("delivered thiếu ngày giao:", ((win.order_status=="delivered") & win.order_delivered_customer_date.isna()).sum())
items = it.groupby("order_id").agg(doanh_thu=("price","sum"), phi_ship=("freight_value","sum"))
pays = pay.groupby("order_id").agg(thanh_toan=("payment_value","sum"))
last = rv.sort_values(["review_answer_timestamp","review_creation_date"]).drop_duplicates("order_id", keep="last")
d = d.join(items, on="order_id").join(pays, on="order_id").merge(last[["order_id","review_score"]], on="order_id", how="left", validate="1:1")
d["ngay_tre"] = (d.order_delivered_customer_date.dt.normalize() - d.order_estimated_delivery_date.dt.normalize()).dt.days
d["tre"] = d.ngay_tre > 0
print(f"== GIAO HÀNG: {len(d)} đơn, trễ {d.tre.mean():.2%} ({d.tre.sum()}), doanh thu {d.doanh_thu.sum():,.0f}")
def summ(g): return g.agg(so_don=("order_id","size"), ti_le_tre=("tre","mean"), diem_tb=("review_score","mean"),
                          ti_le_1_2_sao=("review_score", lambda s:(s.dropna()<=2).mean()))
d["nhom"] = pd.cut(d.ngay_tre, [-999,0,3,7,14,9999], labels=["Đúng hạn","Trễ 1-3","Trễ 4-7","Trễ 8-14","Trễ >14"])
a = summ(d.groupby("nhom", observed=True)); print(a)
print(summ(d.groupby("tre")))
mm = summ(d.groupby(d.order_purchase_timestamp.dt.to_period("M"))); print(mm)

fig, ax = plt.subplots(1,2, figsize=(11,4.2))
a.diem_tb.plot.bar(ax=ax[0], rot=0, title="Điểm review trung bình"); ax[0].set_ylim(0,5)
(a.ti_le_1_2_sao*100).plot.bar(ax=ax[1], rot=0, color="tab:red", title="% đơn bị 1–2 sao")
for x in ax: x.set_xlabel("Số ngày trễ"); x.bar_label(x.containers[0], fmt="%.1f")
plt.tight_layout(); plt.savefig(FIG/"tre_va_review.png", dpi=130); plt.close()

st = summ(d.groupby("customer_state")).sort_values("ti_le_tre", ascending=False)
print("== BANG (>=200 đơn)"); print(st[st.so_don>=200].head(8))
# Người bán / ngành hàng: mỗi cặp (đơn, người bán|ngành) chỉ tính một lần
base = d[["order_id","tre","review_score"]]
il = it.merge(prd[["product_id","product_category_name"]], on="product_id", how="left").merge(tr, on="product_category_name", how="left")
il["nganh"] = il.product_category_name_english.fillna(il.product_category_name).fillna("unknown")
for key, mn in [("seller_id",100), ("nganh",500)]:
    t = summ(il[["order_id",key]].drop_duplicates().merge(base, on="order_id").groupby(key))
    t = t[t.so_don>=mn].sort_values("ti_le_tre", ascending=False)
    t.to_csv(TAB/f"tre_theo_{'nguoi_ban' if key=='seller_id' else 'nganh'}.csv")
    print("==", key, len(t)); print(t.head(8))
