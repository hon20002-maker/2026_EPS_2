import streamlit as st
import pandas as pd
import numpy as np

# 設定網頁標題與風格
st.set_page_config(page_title="股票五等分價值估值財務模型", layout="centered")

st.title("📈 2026 股票五等分價值估值工具")
st.write("輸入股票代號或名稱，系統將自動依據營收動能與近三年本益比推算未來股價區間。")

# 模擬後端聯網查詢資料庫（實際佈署時可串接免費財報API，如 FinMind 或 Fugle）
# 這裡先預載你剛剛算好的台積電與鴻海數據作為示範，並提供自訂輸入
def get_stock_data(stock_id):
    # 預設範例數據
    database = {
        "2317": {"name": "鴻海", "y2025_rev": 80998, "growth": 0.3179, "margin": 0.0268, "shares": 140.03, "pe_high": 17.85, "pe_low": 10.05},
        "2330": {"name": "台積電", "y2025_rev": 38090.54, "growth": 0.3000, "margin": 0.4676, "shares": 259.32, "pe_high": 24.93, "pe_low": 16.71}
    }
    return database.get(stock_id, None)

# 介面輸入區
stock_input = st.text_input("請輸入股票代號（例如：2330 或 2317）：", "2330")

if st.button("開始精算合理股價"):
    data = get_stock_data(stock_input)
    
    if data:
        st.success(f"成功取得 【{data['name']} ({stock_input})】 最新財務數據！")
        
        # 第一步：預估營收
        est_rev = data['y2025_rev'] * (1 + data['growth'])
        # 第二步：預估淨利
        est_net_income = est_rev * data['margin']
        # 第三步：預估 EPS
        est_eps = est_net_income / data['shares']
        
        # 顯示基本預估結果
        col1, col2, col3 = st.columns(3)
        col1.metric("預估 2026 總營收", f"{est_rev:,.1f} 億")
        col2.metric("預估稅後淨利", f"{est_net_income:,.1f} 億")
        col3.metric("預估 2026 EPS", f"{est_eps:.2f} 元", delta_color="inverse")
        
        # 第五步：五等分本益比與股價計算
        pe_range = data['pe_high'] - data['pe_low']
        step = pe_range / 5
        
        pe_points = [data['pe_low'] + step * i for i in range(6)]
        
        intervals = []
        for i in range(5):
            low_pe = pe_points[i]
            high_pe = pe_points[i+1]
            low_price = low_pe * est_eps
            high_price = high_pe * est_eps
            
            # 定義評價
            if i == 0:
                tag = "便宜（下方位置）"
            elif i == 4:
                tag = "昂貴（上方位置）"
            else:
                tag = "合理（中間區域）"
                
            intervals.append({
                "區間位置": f"第 {i+1} 區間",
                "本益比範圍": f"{low_pe:.2f} 倍 ～ {high_pe:.2f} 倍",
                "2026 預估股價區間": f"{low_price:,.1f} 元 ～ {high_price:,.1f} 元",
                "評價等級": tag
            })
            
        df = pd.DataFrame(intervals)
        
        # 輸出 Markdown 表格
        st.subheader("📊 2026 年股票估值五等分區間表")
        st.table(df)
        
    else:
        st.warning("目前示範資料庫僅內建 2330 與 2317。實際應用時可串接台灣股市 API 即可查詢全台股！")