import streamlit as st
import baostock as bs
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os

# --- 页面基础设置 ---
st.set_page_config(page_title="量化复盘工作台", layout="wide")

is_dark = st.sidebar.toggle("🌙 切换为暗黑模式", value=False)

# ================= 核心改造：永久保存本地文件 =================
TRADES_FILE = "my_trades_record.txt"
WATCHLIST_FILE = "my_watchlist.txt"

def load_file(filename):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""

def save_file(filename, text):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text.strip())

if 'my_trades_text' not in st.session_state:
    st.session_state['my_trades_text'] = load_file(TRADES_FILE)
if 'watchlist' not in st.session_state:
    wl_str = load_file(WATCHLIST_FILE)
    st.session_state['watchlist'] = [c.strip() for c in wl_str.split(',') if c.strip()]

# ================= 侧边栏 =================
with st.sidebar.expander("⚙️ 管理我的自选股"):
    if st.session_state['watchlist']:
        stocks_to_remove = []
        for code in st.session_state['watchlist']:
            if st.checkbox(f"删除 {code}", key=f"del_{code}"):
                stocks_to_remove.append(code)
        if st.button("🗑️ 确认移除选中股票"):
            for c in stocks_to_remove:
                st.session_state['watchlist'].remove(c)
            save_file(WATCHLIST_FILE, ",".join(st.session_state['watchlist']))
            st.rerun()
    else:
        st.write("当前暂无自选股。")

st.sidebar.markdown("### 🎯 我的真实实战记录")
st.sidebar.markdown("<span style='font-size:12px; color:gray;'>格式：日期,股票代码,买/卖,价格,手数(可选)。<br>如：2026-11-05,300666,买,196.86,2</span>", unsafe_allow_html=True)

with st.sidebar.form("my_trades_form"):
    my_trades_input = st.text_area(
        "输入你的真实买卖点",
        value=st.session_state['my_trades_text'], 
        placeholder="请输入真实买卖记录...",
        height=250
    )
    submit_trades = st.form_submit_button("💾 保存记录并刷新", use_container_width=True)
    if submit_trades:
        st.session_state['my_trades_text'] = my_trades_input
        save_file(TRADES_FILE, my_trades_input)
        st.toast("✅ 交易记录已永久保存！")
        st.rerun()

final_trades_text = st.session_state['my_trades_text']

# 纯 CSS 规则
base_css = """
    .v-card { border-radius: 10px; padding: 16px; margin-bottom: 16px; }
    .v-card-blue { border: 2px solid #58a6ff; }
    .v-tag-red { background-color: #da3633; color: white; padding: 4px 12px; border-radius: 15px; font-weight: bold; font-size: 14px; }
    .v-tag-green { background-color: #238636; color: white; padding: 4px 12px; border-radius: 15px; font-weight: bold; font-size: 14px; }
    .v-tag-blue { background-color: #1f6feb; color: white; padding: 4px 12px; border-radius: 15px; font-weight: bold; font-size: 14px; }
    .v-strategy-title { font-size: 12px; }
    .v-strategy-text { font-weight: bold; font-size: 14px; }
    .v-table-header { border-bottom: 1px solid; padding-bottom: 8px; font-size: 14px; }
    .v-trade-card { display: flex; justify-content: space-between; align-items: center; padding: 10px; border-radius: 6px; margin-bottom: 8px; }
    .v-trade-b { color: #f85149; font-weight: bold; width: 60px; }
    .v-trade-s { color: #3fb950; font-weight: bold; width: 60px; }
    
    .summary-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 10px; }
    .summary-item { background-color: #0d1117; padding: 8px; border-radius: 6px; border: 1px solid #30363d; text-align: center; }
    .summary-label { font-size: 12px; color: #8b949e; }
    .summary-value { font-size: 15px; font-weight: bold; margin-top: 4px; }

    .param-desc { padding: 10px; font-size: 13px; color: #8b949e; border-left: 3px solid #58a6ff; background-color: rgba(88, 166, 255, 0.05); margin-top: 10px; margin-bottom: 10px; }
    .param-desc b { color: #c9d1d9; }
"""

if is_dark:
    theme_css = """
        .stApp { background-color: #0d1117; color: #c9d1d9; }
        [data-testid="stSidebar"] { background-color: #161b22; border-right: 1px solid #30363d; }
        .v-card { background-color: #161b22; border: 1px solid #30363d; }
        .v-strategy { background-color: #0d1117; border: 1px solid #30363d; padding: 12px; border-radius: 8px; margin-top: 12px; }
        .v-strategy-title { color: #8b949e; }
        .v-strategy-text { color: #d29922; }
        .v-table-header { color: #8b949e; border-bottom-color: #30363d; }
        .v-row-highlight { background-color: rgba(56, 139, 253, 0.15); font-weight: bold; }
        .v-row-normal { border-bottom: 1px solid #21262d; color: #8b949e; }
        .v-trade-card { background-color: #0d1117; }
        .text-main { color: white; }
        .text-sub { color: #8b949e; }
        .summary-item { background-color: #0d1117; border: 1px solid #30363d; }
    """
    plotly_template = "plotly_dark"
else:
    theme_css = """
        .stApp { background-color: #ffffff; color: #24292f; }
        [data-testid="stSidebar"] { background-color: #f6f8fa; border-right: 1px solid #d0d7de; }
        .v-card { background-color: #f6f8fa; border: 1px solid #d0d7de; }
        .v-strategy { background-color: #ffffff; border: 1px solid #d0d7de; padding: 12px; border-radius: 8px; margin-top: 12px; }
        .v-strategy-title { color: #57606a; }
        .v-strategy-text { color: #9a6700; }
        .v-table-header { color: #57606a; border-bottom-color: #d0d7de; }
        .v-row-highlight { background-color: rgba(56, 139, 253, 0.1); font-weight: bold; color: #0969da; }
        .v-row-normal { border-bottom: 1px solid #d0d7de; color: #57606a; }
        .v-trade-card { background-color: #ffffff; border: 1px solid #d0d7de; }
        .text-main { color: #24292f; }
        .text-sub { color: #57606a; }
        .summary-item { background-color: #ffffff; border: 1px solid #d0d7de; }
        .param-desc { color: #57606a; }
    """
    plotly_template = "plotly_white"

st.markdown(f"<style>{base_css}{theme_css}</style>", unsafe_allow_html=True)
text_color = "white" if is_dark else "#24292f"
st.markdown(f"<h2 style='color: {text_color}; margin-bottom: 20px;'>📊 量化复盘工作台</h2>", unsafe_allow_html=True)

if 'backtest_data' not in st.session_state:
    st.session_state['backtest_data'] = None

DEFAULTS = {
    'vol_ratio': 1.5, 'ma_days': 60, 'pct_filter': 5.0, 'profit_threshold': 80.0,
    'macd_sl': -5.0, 'macd_tp': 15.0,
    'trade_lots': 1, 'buy_fee': 0.025, 'sell_fee': 0.125,
    'sl_val': -8.0, 'tp_val': 15.0, 'hold_days': 10
}

# --- 顶部查询与表单区 ---
with st.form("backtest_form"):
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        default_code = st.session_state.get('current_code', '300666')
        code_input = st.text_input("股票代码 (如 300666)", value=default_code).strip()
        if len(code_input) >= 6:
            bs_code = f"sh.{code_input[-6:]}" if code_input[-6:].startswith("6") else f"sz.{code_input[-6:]}"
        else:
            bs_code = code_input
    
    with col2:
        watchlist = st.session_state['watchlist']
        if watchlist:
            selected_wl = st.selectbox("⭐ 快速切换自选股", ["-- 选择 --"] + watchlist)
            if selected_wl != "-- 选择 --" and selected_wl != code_input:
                st.session_state['current_code'] = selected_wl
                st.rerun()
        else:
            st.write("")
    
    with col3:
        freq_label = st.selectbox("K线周期", ["日K线", "周K线", "月K线"])
        freq_map = {"日K线": "d", "周K线": "w", "月K线": "m"}
        freq_code = freq_map[freq_label]
    
    with col4:
        st.write("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        clean_code = code_input[-6:] if len(code_input) >= 6 else code_input
        if clean_code in watchlist:
            if st.form_submit_button("🗑️ 移出自选"):
                watchlist.remove(clean_code)
                save_file(WATCHLIST_FILE, ",".join(watchlist))
                st.rerun()
        else:
            if st.form_submit_button("⭐ 加入自选"):
                if clean_code:
                    watchlist.insert(0, clean_code)
                    st.session_state['watchlist'] = watchlist[:10] 
                    save_file(WATCHLIST_FILE, ",".join(st.session_state['watchlist']))
                    st.rerun()

    # ================= 面板1：入场逻辑与参数 =================
    with st.expander("🔍 展开查看【判定逻辑】与【入场参数调节】", expanded=True):
        strategy_mode = st.radio("🎯 当前策略模式", ["模式A：量价共振 (均线+量价+筹码)", "模式B：MACD 纯波段"], horizontal=True)
        
        param_mode = st.radio("⚙️ 参数控制模式", ["手动调节", "锁定系统默认", "AI 智能寻优 (仅MACD)"], horizontal=True)
        
        is_locked = (param_mode != "手动调节")
        ai_optimize = (param_mode == "AI 智能寻优 (仅MACD)")
        
        if ai_optimize and strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
            st.warning("⚠️ 提示：AI 寻优目前仅支持【模式B：MACD 纯波段】，请切换模式后再试。")
            ai_optimize = False
        
        st.markdown("---")
        
        if strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
            c1, c2, c3, c4 = st.columns(4)
            vol_ratio = c1.number_input("放量突破阈值 (倍)", value=DEFAULTS['vol_ratio'], step=0.1, disabled=is_locked)
            ma_days = c2.number_input("长期均线周期", value=DEFAULTS['ma_days'], step=10, disabled=is_locked)
            pct_filter = c3.number_input("短期涨幅过滤 (近3日 %)", value=DEFAULTS['pct_filter'], step=1.0, disabled=is_locked)
            profit_threshold = c4.number_input("获利筹码阈值 (%)", value=DEFAULTS['profit_threshold'], step=5.0, disabled=is_locked)
            
            macd_buy_mode, macd_sell_mode = "", ""
        else:
            c1, c2 = st.columns(2)
            macd_buy_mode = c1.selectbox("🟢 买入触发条件", ["MACD金叉 (DIF上穿DEA)", "MACD绿柱缩短"], disabled=is_locked)
            macd_sell_mode = c2.selectbox("🔴 卖出触发条件", ["MACD死叉 (DIF下穿DEA)", "MACD红柱缩短"], disabled=is_locked)
            
            if ai_optimize:
                st.info("🤖 AI 寻优已开启：系统将无视上方买卖条件，遍历 864 种组合（含最优防守均线），自动寻找最佳参数。")
            
            vol_ratio, ma_days, pct_filter, profit_threshold = DEFAULTS['vol_ratio'], DEFAULTS['ma_days'], DEFAULTS['pct_filter'], DEFAULTS['profit_threshold']

    # ================= 面板2：出场机制与模拟资金 =================
    with st.expander("⚙️ 展开查看【出场机制】与【模拟资金设置】"):
        if strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
            e1, e2, e3 = st.columns(3)
            sl_mode = e1.radio("止损机制", ["固定比例止损", "移动止损 (回落5%)"], disabled=is_locked)
            stop_loss = e1.number_input("固定止损比例 (%)", value=DEFAULTS['sl_val'], step=1.0, disabled=(is_locked or sl_mode!="固定比例止损"))
            
            tp_mode = e2.radio("止盈机制", ["固定比例止盈", "移动止盈 (回落3%)"], disabled=is_locked)
            take_profit = e2.number_input("固定止盈比例 (%)", value=DEFAULTS['tp_val'], step=1.0, disabled=(is_locked or tp_mode!="固定比例止盈"))
            
            hold_days = e3.number_input("最长持有天数", value=DEFAULTS['hold_days'], step=1, disabled=is_locked)
            macd_sl, macd_tp = DEFAULTS['macd_sl'], DEFAULTS['macd_tp']
        else:
            e1, e2 = st.columns(2)
            macd_sl = e1.number_input("强制止损 (累计 %)", value=DEFAULTS['macd_sl'], step=1.0, disabled=is_locked)
            macd_tp = e2.number_input("强制止盈 (累计 %)", value=DEFAULTS['macd_tp'], step=1.0, disabled=is_locked)
            sl_mode, stop_loss, tp_mode, take_profit, hold_days = "", 0, "", 0, 0

        st.markdown("---")
        c5, c6, c7 = st.columns(3)
        trade_lots = c5.number_input("模拟买入手数 (1手=100股)", value=DEFAULTS['trade_lots'], step=1, disabled=is_locked)
        buy_fee = c6.number_input("买入费率 (%)", value=DEFAULTS['buy_fee'], step=0.005, format="%.3f", disabled=is_locked)
        sell_fee = c7.number_input("卖出费率 (%)", value=DEFAULTS['sell_fee'], step=0.005, format="%.3f", disabled=is_locked)

    # ================= 面板3：策略说明书 =================
    with st.expander("📖 展开查看【策略参数大白话说明书】"):
        if strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
            st.markdown("""
            <div class='param-desc'>
                <b>💡 量价共振怎么调？</b><br>
                • <b>放量倍数 (建议 1.2 ~ 2.5)</b>：调大要求真金白银进场，胜率高但容易踏空；调小买点极多，但容易遇到主力骗线被套。<br>
                • <b>长期均线 (建议 30 ~ 120)</b>：调大做稳妥右侧大趋势，买点少但安全；调小买得早，容易买在半山腰。<br>
                • <b>涨幅过滤 (建议 2 ~ 8)</b>：调大专抓暴力拉升，爆发力强但容易追高；调小做温和潜伏，稳当但涨得慢。<br>
                • <b>获利筹码 (建议 60 ~ 95)</b>：调大要求上方绝对无套牢盘，信号极强但极少；调小上方有抛压，买点多但容易遇阻。<br>
                <br>
                <b>💡 出场机制怎么选？</b><br>
                • <b>止损 (建议 -5 ~ -10)</b>：到了目标死扛，数值越小亏得越少，但也越容易被主力洗盘扫出局。<br>
                • <b>移动止损</b>：只要创新高，止损线跟着上移。专防“赚变亏”，是保住本金的神器。<br>
                • <b>止盈 (建议 10 ~ 20)</b>：到点就跑，胜率高。缺点是容易错失大牛市。<br>
                • <b>移动止盈</b>：不设死目标，从最高点回落才卖，专吃大波段，利润最肥。
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='param-desc'>
                <b>💡 MACD 战法怎么选？</b><br>
                • <b>买金叉 vs 绿柱缩短</b>：金叉买胜率高但滞后，成本高；绿柱缩短买在左侧底部，成本极低，但假信号多，考验心态。<br>
                • <b>卖死叉 vs 红柱缩短</b>：死叉卖能扛住震荡，但利润回吐大；红柱缩短卖（动能衰退就跑）落袋为安最积极。<br>
                • <b>止盈止损防守</b>：不管你MACD怎么选，跌破此处的硬止损/止盈线，系统都会强制平仓，防止大亏或利润飞走。<br>
                <br>
                <b>💡 模拟资金设置说明</b><br>
                • <b>手数/费率</b>：填入你平时买卖的真实手数（1手=100股）。费率默认买入万2.5，卖出千1.25（含印花税），系统会根据你的真实成本计算净盈亏。<br>
                <br>
                <b>💡 AI寻优里的【防守均线】是什么？</b><br>
                实战中死守5日线容易被主力“骗线”洗盘。AI 会自动测试 MA5~MA10 的所有组合，找出这只票最抗揍的防守线。一旦跌破，立刻清仓。
            </div>
            """, unsafe_allow_html=True)

    submitted = st.form_submit_button("🔄 应用参数并重新推演", type="primary")
    
    if submitted:
        st.session_state['current_code'] = clean_code
        st.session_state['current_strategy'] = strategy_mode

# --- 数据处理与回测逻辑 ---
@st.cache_data(ttl=3600)
def get_stock_data(code, freq):
    lg = bs.login()
    rs = bs.query_history_k_data_plus(code, "date,open,high,low,close,volume", 
                                     start_date="2018-01-01", end_date=datetime.today().strftime('%Y-%m-%d'), 
                                     frequency=freq, adjustflag="2")
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    df = pd.DataFrame(data_list, columns=rs.fields)
    bs.logout()
    if df.empty: return None
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df['date'] = pd.to_datetime(df['date'])
    return df.set_index('date')

if submitted:
    with st.spinner(f"正在拉取 {bs_code} 的 {freq_label} 数据..."):
        df = get_stock_data(bs_code, freq_code)
        
    if df is None or len(df) < 100:
        st.error("数据拉取失败，或该周期历史数据不足。")
        st.session_state['backtest_data'] = None
    else:
        df['ma5'] = df['close'].rolling(5).mean()
        df['ma10'] = df['close'].rolling(10).mean()
        df['ma20'] = df['close'].rolling(20).mean()
        df[f'ma{ma_days}'] = df['close'].rolling(ma_days).mean()
        df['ma120'] = df['close'].rolling(120).mean()
        df['ma250'] = df['close'].rolling(250).mean()
        
        for m in range(5, 11):
            df[f'ma{m}'] = df['close'].rolling(m).mean()
        
        df['vol_ma20'] = df['volume'].rolling(20).mean()
        df['pct_3d'] = df['close'].pct_change(3) * 100
        df['profit_ratio'] = df['close'].rolling(60).apply(lambda x: (x < x[-1]).sum() / len(x) * 100, raw=True)

        exp12 = df['close'].ewm(span=12, adjust=False).mean()
        exp26 = df['close'].ewm(span=26, adjust=False).mean()
        df['dif'] = exp12 - exp26
        df['dea'] = df['dif'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = (df['dif'] - df['dea']) * 2

        best_ma_defend = None

        if strategy_mode == "模式B：MACD 纯波段" and ai_optimize:
            best_score = -9999999
            best_params = {}
            buy_modes = ["MACD金叉 (DIF上穿DEA)", "MACD绿柱缩短"]
            sell_modes = ["MACD死叉 (DIF下穿DEA)", "MACD红柱缩短"]
            sl_range = [-8.0, -7.0, -6.0, -5.0, -4.0, -3.0]
            tp_range = [10.0, 13.0, 16.0, 19.0, 22.0, 25.0]
            ma_range = [5, 6, 7, 8, 9, 10]
            
            for b_mode in buy_modes:
                for s_mode in sell_modes:
                    for sl in sl_range:
                        for tp in tp_range:
                            for ma_def in ma_range:
                                in_pos = False
                                ep, ed = 0, None
                                temp_records = []
                                
                                for i in range(25, len(df)):
                                    row = df.iloc[i]
                                    prev_row = df.iloc[i-1]
                                    if not in_pos:
                                        sig = False
                                        if b_mode == "MACD金叉 (DIF上穿DEA)" and prev_row['dif'] <= prev_row['dea'] and row['dif'] > row['dea']: sig = True
                                        if b_mode == "MACD绿柱缩短" and row['macd_hist'] < 0 and row['macd_hist'] > prev_row['macd_hist']: sig = True
                                        if sig:
                                            in_pos = True; ep = row['close']; ed = row.name
                                    else:
                                        pct = (row['close'] - ep) / ep * 100
                                        sig = False
                                        if pct <= sl or pct >= tp: sig = True
                                        if s_mode == "MACD死叉 (DIF下穿DEA)" and prev_row['dif'] >= prev_row['dea'] and row['dif'] < row['dea']: sig = True
                                        if s_mode == "MACD红柱缩短" and row['macd_hist'] > 0 and row['macd_hist'] < prev_row['macd_hist']: sig = True
                                        
                                        if row['close'] < row[f'ma{ma_def}']: sig = True
                                        
                                        if sig:
                                            in_pos = False
                                            buy_cost = ep * trade_lots * 100 * (1 + buy_fee/100)
                                            sell_rev = row['close'] * trade_lots * 100 * (1 - sell_fee/100)
                                            temp_records.append({"profit_amt": sell_rev - buy_cost, "pct": pct})
                                
                                total_profit = sum(r['profit_amt'] for r in temp_records)
                                if total_profit > best_score:
                                    best_score = total_profit
                                    best_params = {"buy": b_mode, "sell": s_mode, "sl": sl, "tp": tp, "ma_defend": ma_def}
                                    
            if best_params:
                best_ma_defend = best_params['ma_defend']
                st.success(f"🎯 **AI寻优完成！** 最优防守线为：**MA{best_ma_defend}**。买入【{best_params['buy']}】 卖出【{best_params['sell']}】 止损【{best_params['sl']}%】 止盈【{best_params['tp']}%】 (预估总盈亏: {best_score:.2f}元)")
                macd_buy_mode = best_params['buy']
                macd_sell_mode = best_params['sell']
                macd_sl = best_params['sl']
                macd_tp = best_params['tp']

        current_close = df['close'].iloc[-1]
        current_ma20 = df['ma20'].iloc[-1]
        current_ma60 = df[f'ma{ma_days}'].iloc[-1]
        
        if current_close > current_ma20 and current_ma20 > current_ma60:
            phase, tag_class, color_code = "上升趋势", "v-tag-red", "#f85149"
        elif current_close < current_ma20 and current_ma20 < current_ma60:
            phase, tag_class, color_code = "下降通道", "v-tag-green", "#3fb950"
        else:
            phase, tag_class, color_code = "震荡筑底/反弹", "v-tag-blue", "#58a6ff"

        trades = []
        trade_records = []
        in_position = False
        entry_price = 0
        entry_date = None
        max_price_since_entry = 0
        
        for i in range(25, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]
            
            if not in_position:
                buy_signal = False
                if strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
                    if (not pd.isna(row['profit_ratio']) and
                        row['volume'] > row['vol_ma20'] * vol_ratio and 
                        row['close'] > row[f'ma{ma_days}'] and 
                        row['pct_3d'] > pct_filter and
                        row['profit_ratio'] > profit_threshold):
                        buy_signal = True
                else: 
                    if macd_buy_mode == "MACD金叉 (DIF上穿DEA)":
                        if prev_row['dif'] <= prev_row['dea'] and row['dif'] > row['dea']: buy_signal = True
                    elif macd_buy_mode == "MACD绿柱缩短":
                        if row['macd_hist'] < 0 and row['macd_hist'] > prev_row['macd_hist']: buy_signal = True

                if buy_signal:
                    in_position = True
                    entry_price = row['close']
                    entry_date = row.name
                    max_price_since_entry = entry_price
                    
            else:
                max_price_since_entry = max(max_price_since_entry, row['high'])
                hold_days_count = (row.name - entry_date).days if freq_code=="d" else i - df.index.get_loc(entry_date)
                pct_change = (row['close'] - entry_price) / entry_price * 100
                
                sell_signal = False
                
                if strategy_mode == "模式A：量价共振 (均线+量价+筹码)":
                    if sl_mode == "固定比例止损" and pct_change <= stop_loss: sell_signal = True
                    if sl_mode == "移动止损 (回落5%)" and (row['close'] - max_price_since_entry) / max_price_since_entry * 100 <= -5: sell_signal = True
                    if tp_mode == "固定比例止盈" and pct_change >= take_profit: sell_signal = True
                    if tp_mode == "移动止盈 (回落3%)" and (row['close'] - max_price_since_entry) / max_price_since_entry * 100 <= -3 and max_price_since_entry > entry_price * 1.05: sell_signal = True
                    if hold_days_count >= hold_days: sell_signal = True
                else: 
                    if pct_change <= macd_sl: sell_signal = True
                    if pct_change >= macd_tp: sell_signal = True
                    
                    if macd_sell_mode == "MACD死叉 (DIF下穿DEA)":
                        if prev_row['dif'] >= prev_row['dea'] and row['dif'] < row['dea']: sell_signal = True
                    elif macd_sell_mode == "MACD红柱缩短":
                        if row['macd_hist'] > 0 and row['macd_hist'] < prev_row['macd_hist']: sell_signal = True
                    
                    check_ma = best_ma_defend if best_ma_defend else 5
                    if row['close'] < row[f'ma{check_ma}']: sell_signal = True
                
                if sell_signal:
                    trades.append(pct_change)
                    in_position = False
                    trade_records.append({
                        "buy_date": entry_date, "sell_date": row.name,
                        "buy_price": entry_price, "sell_price": row['close'], "pct": pct_change
                    })

        if len(trades) > 0:
            win_rate = len([t for t in trades if t > 0]) / len(trades) * 100
            avg_ret = np.mean(trades)
        else:
            win_rate, avg_ret = 0, 0

        st.session_state['backtest_data'] = {
            'df': df, 'trade_records': trade_records, 'win_rate': win_rate, 'avg_ret': avg_ret,
            'phase': phase, 'tag_class': tag_class, 'color_code': color_code,
            'current_close': current_close, 'code_input': code_input, 'freq_label': freq_label, 'freq_code': freq_code,
            'trade_lots': trade_lots, 'buy_fee': buy_fee, 'sell_fee': sell_fee,
            'strategy_mode': strategy_mode, 'best_ma_defend': best_ma_defend
        }

# ================= 页面渲染 =================
if st.session_state['backtest_data'] is not None:
    data = st.session_state['backtest_data']
    df = data['df']
    trade_records = data['trade_records']
    win_rate = data['win_rate']
    avg_ret = data['avg_ret']
    phase = data['phase']
    tag_class = data['tag_class']
    color_code = data['color_code']
    current_close = data['current_close']
    code_input = data['code_input']
    freq_label = data['freq_label']
    freq_code = data['freq_code']
    trade_lots = data['trade_lots']
    buy_fee = data['buy_fee'] / 100
    sell_fee = data['sell_fee'] / 100
    strategy_mode = data['strategy_mode']
    best_ma_defend = data['best_ma_defend']

    if 'is_fullscreen' not in st.session_state:
        st.session_state['is_fullscreen'] = False

    sys_amounts = []
    for i, tr in enumerate(trade_records):
        buy_cost = tr['buy_price'] * trade_lots * 100 * (1 + buy_fee)
        sell_revenue = tr['sell_price'] * trade_lots * 100 * (1 - sell_fee)
        tr['profit_amt'] = sell_revenue - buy_cost
        tr['hold_days'] = (tr['sell_date'] - tr['buy_date']).days
        tr['seq'] = i + 1
        sys_amounts.append(tr['profit_amt'])

    # 解析真实交易（修复：支持未平仓和做T）
    my_real_trades = []
    current_buy = None
    if final_trades_text:
        # 先按日期和买卖排序，保证逻辑正确
        raw_lines = final_trades_text.strip().split('\n')
        parsed_raw = []
        for line in raw_lines:
            parts = line.split(',')
            if len(parts) >= 4:
                try:
                    d = pd.to_datetime(parts[0].strip()).strftime('%Y-%m-%d')
                    stock_code = parts[1].strip()[-6:]
                    typ = parts[2].strip()
                    p = float(parts[3].strip())
                    lots = int(parts[4].strip()) if len(parts) >= 5 else 1 
                    if stock_code == code_input[-6:]:
                        # 买入排前面，卖出排后面（处理做T）
                        sort_order = 0 if typ in ['买', 'B', 'b'] else 1
                        parsed_raw.append({'date': d, 'type': typ, 'price': p, 'lots': lots, 'sort': sort_order})
                except: pass
        
        parsed_raw.sort(key=lambda x: (x['date'], x['sort']))
        
        seq = 1
        for item in parsed_raw:
            if item['type'] in ['买', 'B', 'b']:
                if current_buy: # 如果连续买，不合并，暂时覆盖（正常是一买一卖）
                    current_buy = item 
                else:
                    current_buy = item
            elif item['type'] in ['卖', 'S', 's']:
                if current_buy:
                    # 检查是否同一天（做T）
                    is_t = (current_buy['date'] == item['date'])
                    profit_amt = (item['price'] - current_buy['price']) * current_buy['lots'] * 100 - (current_buy['price'] + item['price']) * current_buy['lots'] * 100 * buy_fee
                    pct = (item['price'] - current_buy['price']) / current_buy['price'] * 100
                    h_days = (pd.to_datetime(item['date']) - pd.to_datetime(current_buy['date'])).days
                    
                    my_real_trades.append({
                        'buy_date': current_buy['date'], 'buy_price': current_buy['price'], 'lots': current_buy['lots'],
                        'sell_date': item['date'], 'sell_price': item['price'], 'pct': pct, 'profit_amt': profit_amt, 
                        'hold_days': h_days, 'seq': seq, 'is_t': is_t
                    })
                    seq += 1
                    current_buy = None
                else:
                    my_real_trades.append({
                        'buy_date': '--', 'buy_price': 0, 'lots': item['lots'],
                        'sell_date': item['date'], 'sell_price': item['price'], 'pct': 0, 'profit_amt': 0, 
                        'hold_days': 0, 'seq': seq, 'is_t': False
                    })
                    seq += 1
                    
        # 拯救最后的未平仓买单
        if current_buy:
            my_real_trades.append({
                'buy_date': current_buy['date'], 'buy_price': current_buy['price'], 'lots': current_buy['lots'],
                'sell_date': None, 'sell_price': None, 'pct': 0, 'profit_amt': 0, 
                'hold_days': (datetime.today() - pd.to_datetime(current_buy['date'])).days, 
                'seq': seq, 'is_t': False
            })

    if st.session_state['is_fullscreen']:
        col_right = st.container()
    else:
        col_left, col_right = st.columns([1, 1.5])
        
        with col_left:
            st.markdown(f"""
            <div class='v-card v-card-blue'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;'>
                    <span style='font-weight:bold; color:{text_color};'>当前阶段判定 ({strategy_mode})</span>
                    <span class='{tag_class}'>{phase}</span>
                </div>
                <div class='text-sub' style='font-size:14px; line-height:1.5;'>
                    股票代码: {code_input} ({freq_label}) | 最新收盘: <span style='color:{color_code}; font-weight:bold;'>{current_close:.2f}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class='v-card'>
                <div style='font-weight:bold; color:{text_color}; margin-bottom:10px;'>历史阶段胜率支撑 <span style='font-size:12px; color:#8b949e; float:right;'>当前模式</span></div>
                <div style='display:flex; font-size:12px;' class='v-table-header'>
                    <div style='flex:2;'>阶段</div>
                    <div style='flex:1; text-align:center;'>胜率</div>
                    <div style='flex:1; text-align:right;'>平均收益</div>
                </div>
                <div style='display:flex; padding:10px 0; font-size:14px;' class='v-row-highlight'>
                    <div style='flex:2;'>当前策略</div>
                    <div style='flex:1; text-align:center;'>{win_rate:.1f}%</div>
                    <div style='flex:1; text-align:right;'>+{avg_ret:.2f}%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            tab1, tab2 = st.tabs(["🤖 系统历史信号复盘", "👤 我的真实实战记录"])
            
            with tab1:
                if trade_records:
                    for tr in trade_records[-5:][::-1]: 
                        color = "#f85149" if tr['pct'] > 0 else "#3fb950"
                        st.markdown(f"""
                        <div class='v-trade-card'>
                            <div class='v-trade-b'>B{tr['seq']} (买)</div>
                            <div class='text-main' style='font-size:12px;'>均价 {tr['buy_price']:.2f} | {trade_lots}手</div>
                            <div class='text-sub' style='font-size:12px;'>日期：{tr['buy_date'].strftime('%Y-%m-%d')}</div>
                        </div>
                        <div class='v-trade-card' style='margin-top:-4px;'>
                            <div class='v-trade-s'>S{tr['seq']} (卖)</div>
                            <div class='text-main' style='font-size:12px;'>均价 {tr['sell_price']:.2f}</div>
                            <div style='color:{color}; font-size:12px;'>{tr['sell_date'].strftime('%Y-%m-%d')} ({tr['pct']:+.2f}%) | 金额:{tr['profit_amt']:+.2f}元</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    if len(trade_records) > 0:
                        total_win = sum(1 for p in sys_amounts if p > 0)
                        total_loss = sum(1 for p in sys_amounts if p <= 0)
                        sum_profit = sum(p for p in sys_amounts if p > 0)
                        sum_loss = sum(p for p in sys_amounts if p <= 0)
                        net_profit = sum_profit + sum_loss
                        avg_profit = sum_profit / total_win if total_win > 0 else 0
                        avg_loss = abs(sum_loss / total_loss) if total_loss > 0 else 0
                        pnl_ratio = avg_profit / avg_loss if avg_loss > 0 else 0
                        max_profit = max(sys_amounts) if sys_amounts else 0
                        max_loss = min(sys_amounts) if sys_amounts else 0
                        avg_hold = np.mean([tr['hold_days'] for tr in trade_records])

                        st.markdown(f"""
                        <div class='v-card' style='border-color: #a371f7;'>
                            <div style='font-weight:bold; color:{text_color}; margin-bottom:10px;'>📊 系统历史汇总分析</div>
                            <div class='summary-grid'>
                                <div class='summary-item'><div class='summary-label'>总交易次数</div><div class='summary-value'>{len(trade_records)} 次</div></div>
                                <div class='summary-item'><div class='summary-label'>总胜率</div><div class='summary-value' style='color:#f85149;'>{win_rate:.1f}%</div></div>
                                <div class='summary-item'><div class='summary-label'>总盈利</div><div class='summary-value' style='color:#f85149;'>+{sum_profit:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>总亏损</div><div class='summary-value' style='color:#3fb950;'>{sum_loss:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>净盈亏</div><div class='summary-value' style='color:{"#f85149" if net_profit>0 else "#3fb950"};'>{net_profit:+.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>盈亏比</div><div class='summary-value'>{pnl_ratio:.2f}</div></div>
                                <div class='summary-item'><div class='summary-label'>最大单笔盈利</div><div class='summary-value' style='color:#f85149;'>+{max_profit:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>最大单笔亏损</div><div class='summary-value' style='color:#3fb950;'>{max_loss:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>平均持仓</div><div class='summary-value'>{avg_hold:.1f} 天</div></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("所选参数下，系统未触发交易。")
                    
            with tab2:
                if my_real_trades:
                    for tr in my_real_trades[::-1]: 
                        color = "#f85149" if tr['pct'] > 0 else "#3fb950"
                        # 处理未平仓展示
                        s_date_str = "持仓中" if not tr['sell_date'] else tr['sell_date']
                        s_price_str = "未卖出" if not tr['sell_price'] else f"{tr['sell_price']:.2f}"
                        profit_str = "浮动盈亏" if not tr['sell_date'] else f"{tr['profit_amt']:+.2f}元"
                        
                        # 判断是否是做T
                        b_tag = f"T{tr['seq']} (做T)" if tr['is_t'] else f"B{tr['seq']} (买)"
                        s_tag = f"T{tr['seq']} (做T)" if tr['is_t'] else f"S{tr['seq']} (卖)"
                        
                        st.markdown(f"""
                        <div class='v-trade-card'>
                            <div class='v-trade-b'>{b_tag}</div>
                            <div class='text-main' style='font-size:12px;'>均价 {tr['buy_price']:.2f} | {tr['lots']}手</div>
                            <div class='text-sub' style='font-size:12px;'>日期：{tr['buy_date']}</div>
                        </div>
                        <div class='v-trade-card' style='margin-top:-4px;'>
                            <div class='v-trade-s'>{s_tag}</div>
                            <div class='text-main' style='font-size:12px;'>均价 {s_price_str}</div>
                            <div style='color:{color}; font-size:12px;'>{s_date_str} ({tr['pct']:+.2f}%) | {profit_str}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    my_amounts = [t['profit_amt'] for t in my_real_trades if t['sell_date']]
                    if len(my_amounts) > 0:
                        my_total = len(my_amounts)
                        my_win = sum(1 for p in my_amounts if p > 0)
                        my_loss = sum(1 for p in my_amounts if p <= 0)
                        my_win_rate = my_win / my_total * 100
                        my_sum_profit = sum(p for p in my_amounts if p > 0)
                        my_sum_loss = sum(p for p in my_amounts if p <= 0)
                        my_net = my_sum_profit + my_sum_loss
                        my_avg_profit = my_sum_profit / my_win if my_win > 0 else 0
                        my_avg_loss = abs(my_sum_loss / my_loss) if my_loss > 0 else 0
                        my_pnl_ratio = my_avg_profit / my_avg_loss if my_avg_loss > 0 else 0
                        my_max_profit = max(my_amounts)
                        my_max_loss = min(my_amounts)
                        my_avg_hold = np.mean([t['hold_days'] for t in my_real_trades if t['sell_date']])

                        st.markdown(f"""
                        <div class='v-card' style='border-color: #58a6ff;'>
                            <div style='font-weight:bold; color:{text_color}; margin-bottom:10px;'>👤 我的真实汇总分析</div>
                            <div class='summary-grid'>
                                <div class='summary-item'><div class='summary-label'>总交易次数</div><div class='summary-value'>{my_total} 次</div></div>
                                <div class='summary-item'><div class='summary-label'>总胜率</div><div class='summary-value' style='color:#f85149;'>{my_win_rate:.1f}%</div></div>
                                <div class='summary-item'><div class='summary-label'>总盈利</div><div class='summary-value' style='color:#f85149;'>+{my_sum_profit:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>总亏损</div><div class='summary-value' style='color:#3fb950;'>{my_sum_loss:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>净盈亏</div><div class='summary-value' style='color:{"#f85149" if my_net>0 else "#3fb950"};'>{my_net:+.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>盈亏比</div><div class='summary-value'>{my_pnl_ratio:.2f}</div></div>
                                <div class='summary-item'><div class='summary-label'>最大单笔盈利</div><div class='summary-value' style='color:#f85149;'>+{my_max_profit:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>最大单笔亏损</div><div class='summary-value' style='color:#3fb950;'>{my_max_loss:.2f}元</div></div>
                                <div class='summary-item'><div class='summary-label'>平均持仓</div><div class='summary-value'>{my_avg_hold:.1f} 天</div></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("该股票暂无真实交易记录。")

    with col_right:
        # 顶部控制栏（全屏按钮 + 色带开关）
        c_ctrl1, c_ctrl2 = st.columns([1, 1])
        with c_ctrl1:
            st.toggle("⛶ 开启 / 关闭 K线全屏展示", key="is_fullscreen")
        with c_ctrl2:
            band_mode = st.selectbox("🎨 交易色带显示", ["全部显示", "仅显示我的实盘", "仅显示系统测试", "关闭色带"])
            
        st.markdown("<div class='v-card'>", unsafe_allow_html=True)
        
        st.markdown(f"<div style='font-weight:bold; color:{text_color}; margin-bottom:10px;'>{freq_label}展示 (前复权)</div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style='background-color: rgba(88, 166, 255, 0.1); padding: 8px; border-radius: 6px; font-size: 13px; color: #8b949e; margin-bottom: 10px;'>
            <b>💡 符号说明：</b> 
            <span style='color:#f85149; font-weight:bold;'>B (红)</span> = 买入 | 
            <span style='color:#3fb950; font-weight:bold;'>S (绿)</span> = 卖出 | 
            <span style='color:#d29922; font-weight:bold;'>T (橙)</span> = 同一天做T | 
            <span style='color:#8b949e;'>色带垫底(红盈绿亏)不影响K线</span>
        </div>
        """, unsafe_allow_html=True)

        fig = make_subplots(rows=3, cols=1, shared_xaxes=True, 
                            vertical_spacing=0.03, 
                            row_heights=[0.6, 0.2, 0.2])

        fig.add_trace(go.Candlestick(
            x=df.index, open=df['open'], high=df['high'], low=df['low'], close=df['close'], 
            increasing_fillcolor='#f85149', increasing_line_color='#f85149', 
            decreasing_fillcolor='#3fb950', decreasing_line_color='#3fb950', 
            line=dict(width=1), name='K线'
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(x=df.index, y=df['ma5'], line=dict(color='#a371f7', width=1.2), name='MA5'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma10'], line=dict(color='#db61a2', width=1.2), name='MA10'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma20'], line=dict(color='#d29922', width=1.2), name='MA20'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma120'], line=dict(color='#7d8590', width=1.5), name='MA120'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma250'], line=dict(color='#e3b341', width=1.5), name='MA250'), row=1, col=1)
        
        if best_ma_defend:
            fig.add_trace(go.Scatter(
                x=df.index, y=df[f'ma{best_ma_defend}'], 
                line=dict(color='#00ffff', width=2.5, dash='dash'),
                name=f'最优防守线(MA{best_ma_defend})'
            ), row=1, col=1)

        # ================== 1. 绘制系统色带与买卖点 ==================
        if trade_records and band_mode in ["全部显示", "仅显示系统测试"]:
            for tr in trade_records:
                # 画色带 (layer='below' 保证在K线下面)
                color = 'rgba(248, 81, 73, 0.1)' if tr['pct'] > 0 else 'rgba(63, 185, 80, 0.1)'
                fig.add_shape(type="rect",
                    x0=tr['buy_date'], y0=0, x1=tr['sell_date'], y1=1,
                    xref="x", yref="paper", fillcolor=color, opacity=1, layer="below", line_width=0)

        if trade_records:
            buy_dates = [tr['buy_date'] for tr in trade_records]
            buy_y = [tr['buy_price'] for tr in trade_records]
            buy_hover = [f"<b>系统买入 {tr['seq']}</b><br>日期: {tr['buy_date'].strftime('%Y-%m-%d')}<br>价格: {tr['buy_price']:.2f}" for tr in trade_records]
            
            sell_dates = [tr['sell_date'] for tr in trade_records]
            sell_y = [tr['sell_price'] for tr in trade_records]
            sell_hover = []
            for tr in trade_records:
                pct_col = '#f85149' if tr['pct'] > 0 else '#3fb950'
                amt_col = '#f85149' if tr['profit_amt'] > 0 else '#3fb950'
                sell_hover.append(f"<b>系统卖出 {tr['seq']}</b><br>日期: {tr['sell_date'].strftime('%Y-%m-%d')}<br>价格: {tr['sell_price']:.2f}<br>盈亏比例: <span style='color:{pct_col};'>{tr['pct']:+.2f}%</span><br>盈亏金额: <span style='color:{amt_col};'>{tr['profit_amt']:+.2f}元</span>")
            
            fig.add_trace(go.Scatter(x=buy_dates, y=buy_y, mode='markers',
                marker=dict(symbol='triangle-up', size=12, color='#f85149', line=dict(width=1, color='white')),
                hovertext=buy_hover, hoverinfo='text', name='系统买点', showlegend=False), row=1, col=1)
            
            fig.add_trace(go.Scatter(x=sell_dates, y=sell_y, mode='markers',
                marker=dict(symbol='triangle-down', size=12, color='#3fb950', line=dict(width=1, color='white')),
                hovertext=sell_hover, hoverinfo='text', name='系统卖点', showlegend=False), row=1, col=1)

        # ================== 2. 绘制真实色带与买卖点 ==================
        if my_real_trades and band_mode in ["全部显示", "仅显示我的实盘"]:
            for tr in my_real_trades:
                if tr['sell_date']: # 平仓色带
                    color = 'rgba(248, 81, 73, 0.2)' if tr['pct'] > 0 else 'rgba(63, 185, 80, 0.2)'
                    fig.add_shape(type="rect",
                        x0=tr['buy_date'], y0=0, x1=tr['sell_date'], y1=1,
                        xref="x", yref="paper", fillcolor=color, opacity=1, layer="below", line_width=0)
                else: # 未平仓色带，一直画到最后一天
                    last_date = df.index[-1]
                    fig.add_shape(type="rect",
                        x0=tr['buy_date'], y0=0, x1=last_date, y1=1,
                        xref="x", yref="paper", fillcolor='rgba(210, 153, 34, 0.15)', opacity=1, layer="below", line_width=0)

        if my_real_trades:
            my_buy_dates, my_buy_y, my_buy_text, my_buy_hover = [], [], [], []
            my_sell_dates, my_sell_y, my_sell_text, my_sell_hover = [], [], [], []
            
            for tr in my_real_trades:
                if tr['buy_date'] != '--':
                    my_buy_dates.append(pd.to_datetime(tr['buy_date']))
                    my_buy_y.append(tr['buy_price'])
                    b_txt = f"T{tr['seq']}" if tr['is_t'] else f"B{tr['seq']}"
                    my_buy_text.append(b_txt)
                    my_buy_hover.append(f"<b>我的买入 {tr['seq']}</b><br>日期: {tr['buy_date']}<br>价格: {tr['buy_price']:.2f}<br>手数: {tr['lots']}手")
                    
                if tr['sell_date']:
                    my_sell_dates.append(pd.to_datetime(tr['sell_date']))
                    my_sell_y.append(tr['sell_price'])
                    s_txt = f"T{tr['seq']}" if tr['is_t'] else f"S{tr['seq']}"
                    my_sell_text.append(s_txt)
                    pct_col = '#f85149' if tr['pct'] > 0 else '#3fb950'
                    amt_col = '#f85149' if tr['profit_amt'] > 0 else '#3fb950'
                    my_sell_hover.append(f"<b>我的卖出 {tr['seq']}</b><br>日期: {tr['sell_date']}<br>价格: {tr['sell_price']:.2f}<br>盈亏比例: <span style='color:{pct_col};'>{tr['pct']:+.2f}%</span><br>盈亏金额: <span style='color:{amt_col};'>{tr['profit_amt']:+.2f}元</span>")
        
            # 买入点 (B 或 T)
            if my_buy_dates:
                fig.add_trace(go.Scatter(x=my_buy_dates, y=my_buy_y, mode='markers+text',
                    marker=dict(symbol='circle', size=12, color='#f85149' if not tr['is_t'] else '#d29922'),
                    text=my_buy_text, textposition='bottom center',
                    textfont=dict(color='#f85149' if not tr['is_t'] else '#d29922', size=14, weight='bold'),
                    hovertext=my_buy_hover, hoverinfo='text', name='我的买入', showlegend=False), row=1, col=1)
                
            # 卖出点 (S 或 T)
            if my_sell_dates:
                fig.add_trace(go.Scatter(x=my_sell_dates, y=my_sell_y, mode='markers+text',
                    marker=dict(symbol='circle', size=12, color='#3fb950' if not tr['is_t'] else '#d29922'),
                    text=my_sell_text, textposition='top center',
                    textfont=dict(color='#3fb950' if not tr['is_t'] else '#d29922', size=14, weight='bold'),
                    hovertext=my_sell_hover, hoverinfo='text', name='我的卖出', showlegend=False), row=1, col=1)

        vol_colors = ['#f85149' if c >= o else '#3fb950' for c, o in zip(df['close'], df['open'])]
        fig.add_trace(go.Bar(x=df.index, y=df['volume'], marker_color=vol_colors, name='成交量', showlegend=False), row=2, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['vol_ma20'], line=dict(color='#d29922', width=1), name='20日均量', showlegend=False), row=2, col=1)

        macd_colors = ['#f85149' if v >= 0 else '#3fb950' for v in df['macd_hist']]
        fig.add_trace(go.Bar(x=df.index, y=df['macd_hist'], marker_color=macd_colors, name='MACD', showlegend=False), row=3, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['dif'], line=dict(color='#d29922', width=1), name='DIF', showlegend=False), row=3, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['dea'], line=dict(color='#58a6ff', width=1), name='DEA', showlegend=False), row=3, col=1)

        start_idx = max(0, len(df) - 120)
        default_range = [df.index[start_idx], df.index[-1]]
        
        y_min = df['low'].min() * 0.85
        y_max = df['high'].max() * 1.15

        chart_height = 1200 if st.session_state['is_fullscreen'] else 800

        fig.update_layout(
            height=chart_height,
            xaxis_rangeslider_visible=False, 
            template=plotly_template,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            dragmode='pan',
            hovermode='closest', 
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        fig.update_yaxes(range=[y_min, y_max], row=1, col=1)
        fig.update_xaxes(
            range=default_range, 
            rangebreaks=[dict(bounds=["sat", "mon"])] if freq_code == "d" else [],
            rangeslider_visible=False
        )

        st.plotly_chart(fig, use_container_width=True, config={
            'displayModeBar': False,
            'scrollZoom': True
        })
        st.markdown("</div>", unsafe_allow_html=True)

else:
    st.info("👆 请在上方确认参数，并点击「应用参数并重新推演」。")
