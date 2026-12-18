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

# ================= 永久保存本地文件 =================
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
    .v-trade-b { color: #f85149; font-weight: bold; width: 70px; }
    .v-trade-s { color: #3fb950; font-weight: bold; width: 70px; }
    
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
    'c_tol': 0.5, 'c_slope_n': 3, 'c_slope_th': 0.0, 'c_bias_max': 8.0,
    'c_trail': 5.0, 'c_sl': -5.0, 'c_confirm': 1, 'c_cooldown': 3,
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
        strategy_mode = st.radio(
            "🎯 当前策略模式", 
            ["模式A：量价共振 (均线+量价+筹码)", "模式B：MACD 纯波段", "模式C：MA5 生命线趋势 (固定底线+斜率)"], 
            horizontal=True
        )
        
        param_mode = st.radio("⚙️ 参数控制模式", ["手动调节", "锁定系统默认", "AI 智能寻优"], horizontal=True)
        
        is_locked = (param_mode != "手动调节")
        ai_optimize = (param_mode == "AI 智能寻优")
        
        if ai_optimize and strategy_mode.startswith("模式A"):
            st.warning("⚠️ 提示：AI 寻优目前支持【模式B】和【模式C】，模式A请手动调参。")
            ai_optimize = False
        
        st.markdown("---")
        
        if strategy_mode.startswith("模式A"):
            c1, c2, c3, c4 = st.columns(4)
            vol_ratio = c1.number_input("放量突破阈值 (倍)", value=DEFAULTS['vol_ratio'], step=0.1, disabled=is_locked)
            ma_days = c2.number_input("长期均线周期", value=DEFAULTS['ma_days'], step=10, disabled=is_locked)
            pct_filter = c3.number_input("短期涨幅过滤 (近3日 %)", value=DEFAULTS['pct_filter'], step=1.0, disabled=is_locked)
            profit_threshold = c4.number_input("获利筹码阈值 (%)", value=DEFAULTS['profit_threshold'], step=5.0, disabled=is_locked)
            
            macd_buy_mode, macd_sell_mode = "", ""
            c_buy_mode = "站上MA5且斜率向上"
            c_tol, c_slope_n, c_slope_th, c_bias_max = 0.5, 3, 0.0, 8.0
            c_confirm, c_use_yin, c_use_big_yin, c_use_shadow, c_use_breakeven = 1, True, True, False, True
            c_trail, c_sl, c_cooldown, c_trend_filter = 5.0, -5.0, 3, True

        elif strategy_mode.startswith("模式B"):
            c1, c2 = st.columns(2)
            macd_buy_mode = c1.selectbox("🟢 买入触发条件", ["MACD金叉 (DIF上穿DEA)", "MACD绿柱缩短"], disabled=is_locked)
            macd_sell_mode = c2.selectbox("🔴 卖出触发条件", ["MACD死叉 (DIF下穿DEA)", "MACD红柱缩短"], disabled=is_locked)
            
            if ai_optimize:
                st.info("🤖 AI 寻优已开启：将遍历 864 种组合（含 MA5~MA10 防守线），自动寻找净盈亏最高参数。")
            
            vol_ratio, ma_days, pct_filter, profit_threshold = DEFAULTS['vol_ratio'], DEFAULTS['ma_days'], DEFAULTS['pct_filter'], DEFAULTS['profit_threshold']
            c_buy_mode, c_tol, c_slope_n, c_slope_th, c_bias_max = "站上MA5且斜率向上", 0.5, 3, 0.0, 8.0
            c_confirm, c_use_yin, c_use_big_yin, c_use_shadow, c_use_breakeven = 1, True, True, False, True
            c_trail, c_sl, c_cooldown, c_trend_filter = 5.0, -5.0, 3, True

        else:
            # 模式C升级参数
            st.markdown("**📈 模式C：MA5 生命线底线 + 斜率/反包/冷却期/趋势过滤**")
            c1, c2, c3 = st.columns(3)
            c_buy_mode = c1.selectbox(
                "🟢 买入方式", 
                ["站上MA5且斜率向上", "回踩MA5不破且斜率向上", "阳线反包站上MA5"],
                disabled=is_locked
            )
            c_bias_max = c2.number_input("乖离率上限 (高于MA5 %不追)", value=DEFAULTS['c_bias_max'], step=1.0, disabled=is_locked)
            c_slope_n = c3.number_input("斜率计算周期 (天)", value=DEFAULTS['c_slope_n'], step=1, min_value=2, max_value=5, disabled=is_locked)

            c4, c5, c6 = st.columns(3)
            c_slope_th = c4.number_input("斜率阈值 (%) 可填负值放宽", value=DEFAULTS['c_slope_th'], step=0.1, disabled=is_locked)
            c_tol = c5.number_input("跌破MA5容差 (%)", value=DEFAULTS['c_tol'], step=0.1, disabled=is_locked)
            c_confirm = c6.selectbox("跌破确认方式", [1, 2], format_func=lambda x: "尾盘当天确认" if x == 1 else "连续2天确认", disabled=is_locked)

            c7, c8 = st.columns(2)
            c_cooldown = c7.number_input("卖出冷却期 (天内不买回)", value=DEFAULTS['c_cooldown'], step=1, min_value=0, disabled=is_locked)
            c_trend_filter = c8.checkbox("下跌通道严控买入 (要求放量+斜率>0)", value=True, disabled=is_locked)

            st.markdown("**🛡️ 逃顶与大阴线规避规则（可勾选）：**")
            y1, y2, y3, y4 = st.columns(4)
            c_use_yin = y1.checkbox("由阳转阴(首根阴线)尾盘走", value=True, disabled=is_locked)
            c_use_big_yin = y2.checkbox("放量大阴线立即走", value=True, disabled=is_locked)
            c_use_shadow = y3.checkbox("长上影/冲高回落走", value=False, disabled=is_locked)
            c_use_breakeven = y4.checkbox("盈利后保本线(不赚变亏)", value=True, disabled=is_locked)

            if ai_optimize:
                st.info("🤖 模式C AI寻优已开启：遍历 864 组（含放宽斜率、反包买点、冷却期、趋势过滤），并惩罚高频交易，按综合评分输出前5名。")
            
            vol_ratio, ma_days, pct_filter, profit_threshold = DEFAULTS['vol_ratio'], DEFAULTS['ma_days'], DEFAULTS['pct_filter'], DEFAULTS['profit_threshold']
            macd_buy_mode, macd_sell_mode = "", ""

    # ================= 面板2：出场机制与模拟资金 =================
    with st.expander("⚙️ 展开查看【出场机制】与【模拟资金设置】"):
        if strategy_mode.startswith("模式A"):
            e1, e2, e3 = st.columns(3)
            sl_mode = e1.radio("止损机制", ["固定比例止损", "移动止损 (回落5%)"], disabled=is_locked)
            stop_loss = e1.number_input("固定止损比例 (%)", value=DEFAULTS['sl_val'], step=1.0, disabled=(is_locked or sl_mode!="固定比例止损"))
            
            tp_mode = e2.radio("止盈机制", ["固定比例止盈", "移动止盈 (回落3%)"], disabled=is_locked)
            take_profit = e2.number_input("固定止盈比例 (%)", value=DEFAULTS['tp_val'], step=1.0, disabled=(is_locked or tp_mode!="固定比例止盈"))
            
            hold_days = e3.number_input("最长持有天数", value=DEFAULTS['hold_days'], step=1, disabled=is_locked)
            macd_sl, macd_tp = DEFAULTS['macd_sl'], DEFAULTS['macd_tp']
            c_trail, c_sl = DEFAULTS['c_trail'], DEFAULTS['c_sl']
        elif strategy_mode.startswith("模式B"):
            e1, e2 = st.columns(2)
            macd_sl = e1.number_input("强制止损 (累计 %)", value=DEFAULTS['macd_sl'], step=1.0, disabled=is_locked)
            macd_tp = e2.number_input("强制止盈 (累计 %)", value=DEFAULTS['macd_tp'], step=1.0, disabled=is_locked)
            sl_mode, stop_loss, tp_mode, take_profit, hold_days = "", 0, "", 0, 0
            c_trail, c_sl = DEFAULTS['c_trail'], DEFAULTS['c_sl']
        else:
            e1, e2 = st.columns(2)
            c_trail = e1.number_input("移动止盈 (从最高点回撤 %)", value=DEFAULTS['c_trail'], step=1.0, disabled=is_locked)
            c_sl = e2.number_input("硬止损 (累计 %)", value=DEFAULTS['c_sl'], step=1.0, disabled=is_locked)
            sl_mode, stop_loss, tp_mode, take_profit, hold_days = "", 0, "", 0, 0
            macd_sl, macd_tp = DEFAULTS['macd_sl'], DEFAULTS['macd_tp']

        st.markdown("---")
        c5, c6, c7 = st.columns(3)
        trade_lots = c5.number_input("模拟买入手数 (1手=100股)", value=DEFAULTS['trade_lots'], step=1, disabled=is_locked)
        buy_fee = c6.number_input("买入费率 (%)", value=DEFAULTS['buy_fee'], step=0.005, format="%.3f", disabled=is_locked)
        sell_fee = c7.number_input("卖出费率 (%)", value=DEFAULTS['sell_fee'], step=0.005, format="%.3f", disabled=is_locked)

    # ================= 面板3：策略说明书 =================
    with st.expander("📖 展开查看【策略参数大白话说明书】"):
        if strategy_mode.startswith("模式A"):
            st.markdown("""
            <div class='param-desc'>
                <b>💡 模式A：量价共振怎么调？</b><br>
                • <b>放量倍数 (1.2 ~ 2.5)</b>：调大过滤假突破但易踏空；调小买点多但易骗线。<br>
                • <b>长期均线 (30 ~ 120)</b>：调大做右侧稳妥但买点少；调小买得早易买半山腰。<br>
                • <b>涨幅过滤 (2 ~ 8)</b>：调大专抓暴力拉升；调小温和潜伏。<br>
                • <b>获利筹码 (60 ~ 95)</b>：调大上方无套牢极强但极少；调小抛压大但买点多。
            </div>
            """, unsafe_allow_html=True)
        elif strategy_mode.startswith("模式B"):
            st.markdown("""
            <div class='param-desc'>
                <b>💡 模式B：MACD 战法怎么选？</b><br>
                • <b>买金叉 vs 绿柱缩短</b>：金叉胜率高但滞后成本高；绿柱缩短买左侧底部但假信号多。<br>
                • <b>卖死叉 vs 红柱缩短</b>：死叉能扛震荡但利润回吐；红柱缩短落袋积极。<br>
                • <b>AI寻优</b>：遍历 864 组合（含 MA5~MA10 防守线），前5名供参考防过拟合。
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='param-desc'>
                <b>💡 模式C：MA5 生命线趋势（升级版）</b><br>
                • <b>MA5 固定底线</b>：不区分反弹/反转，站上就跟，跌破防。<br>
                • <b>斜率阈值可放宽到 0 或 -0.2%</b>：解决“刚站上MA5但均线还没拐头不敢买”的问题；调太高会慢半拍，调太低易被骗。<br>
                • <b>新增“阳线反包站上MA5”</b>：不必等斜率完全转正，放量阳线重新站回MA5就接回，适合上升波段回踩。<br>
                • <b>下跌通道严控</b>：MA20<MA60且向下时，要求放量+斜率>0才买，避免接飞刀；调严可能错过下跌大反弹，但减少磨损。<br>
                • <b>卖出冷却期（默认3天）</b>：卖完立刻冷静，防止刚卖又追来回打脸。<br>
                • <b>AI寻优</b>：遍历 864 组，并按“净盈亏 - 交易次数惩罚”综合评分，选出低频高质组合，输出前5名含次数/平均每笔，避免再出现229次只赚15元的高频白干。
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
        df['ma60'] = df['close'].rolling(60).mean()
        df[f'ma{ma_days}'] = df['close'].rolling(ma_days).mean()
        df['ma120'] = df['close'].rolling(120).mean()
        df['ma250'] = df['close'].rolling(250).mean()
        
        for m in range(5, 11):
            df[f'ma{m}'] = df['close'].rolling(m).mean()
        
        df['vol_ma20'] = df['volume'].rolling(20).mean()
        df['pct_3d'] = df['close'].pct_change(3) * 100
        df['pct_chg'] = df['close'].pct_change() * 100
        df['profit_ratio'] = df['close'].rolling(60).apply(lambda x: (x < x[-1]).sum() / len(x) * 100, raw=True)

        exp12 = df['close'].ewm(span=12, adjust=False).mean()
        exp26 = df['close'].ewm(span=26, adjust=False).mean()
        df['dif'] = exp12 - exp26
        df['dea'] = df['dif'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = (df['dif'] - df['dea']) * 2

        best_ma_defend = None
        opt_top5 = None

        # ================== 模式B AI 寻优 ==================
        if strategy_mode.startswith("模式B") and ai_optimize:
            close_np = df['close'].values
            dif_np = df['dif'].values
            dea_np = df['dea'].values
            hist_np = df['macd_hist'].values
            ma_defend_np = {m: df[f'ma{m}'].values for m in range(5, 11)}
            n = len(df)

            results_b = []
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
                                ep = 0
                                total_profit = 0
                                win_c = 0
                                trade_c = 0
                                sum_win = 0
                                sum_loss = 0
                                ma_arr = ma_defend_np[ma_def]
                                
                                for i in range(25, n):
                                    if not in_pos:
                                        sig = False
                                        if b_mode == "MACD金叉 (DIF上穿DEA)":
                                            if dif_np[i-1] <= dea_np[i-1] and dif_np[i] > dea_np[i]: sig = True
                                        elif b_mode == "MACD绿柱缩短":
                                            if hist_np[i] < 0 and hist_np[i] > hist_np[i-1]: sig = True
                                        if sig:
                                            in_pos = True
                                            ep = close_np[i]
                                    else:
                                        pct = (close_np[i] - ep) / ep * 100
                                        sig = False
                                        if pct <= sl or pct >= tp: sig = True
                                        if s_mode == "MACD死叉 (DIF下穿DEA)":
                                            if dif_np[i-1] >= dea_np[i-1] and dif_np[i] < dea_np[i]: sig = True
                                        elif s_mode == "MACD红柱缩短":
                                            if hist_np[i] > 0 and hist_np[i] < hist_np[i-1]: sig = True
                                        if close_np[i] < ma_arr[i]: sig = True
                                        if sig:
                                            in_pos = False
                                            buy_cost = ep * trade_lots * 100 * (1 + buy_fee/100)
                                            sell_rev = close_np[i] * trade_lots * 100 * (1 - sell_fee/100)
                                            prof = sell_rev - buy_cost
                                            total_profit += prof
                                            trade_c += 1
                                            if prof > 0:
                                                win_c += 1
                                                sum_win += prof
                                            else:
                                                sum_loss += abs(prof)
                                
                                if trade_c > 0:
                                    wr = win_c / trade_c * 100
                                    pnl_r = (sum_win / win_c) / (sum_loss / (trade_c - win_c)) if (win_c > 0 and trade_c > win_c and sum_loss > 0) else 0
                                    avg_p = total_profit / trade_c
                                    score_b = total_profit - trade_c * 25
                                    results_b.append({
                                        "评分": score_b, "净盈亏": total_profit, "胜率": wr, "盈亏比": pnl_r, 
                                        "次数": trade_c, "平均每笔": avg_p,
                                        "买入": b_mode, "卖出": s_mode, "止损": sl, "止盈": tp, "防守线": f"MA{ma_def}"
                                    })
            results_b.sort(key=lambda x: x["评分"], reverse=True)
            if results_b:
                opt_top5 = results_b[:5]
                best = results_b[0]
                best_ma_defend = int(best["防守线"].replace("MA", ""))
                st.success(f"🎯 **模式B AI寻优完成（前5名已列出）！** 最优防守线：**{best['防守线']}** | 买入【{best['买入']}】 卖出【{best['卖出']}】 止损【{best['止损']}%】 止盈【{best['止盈']}%】 (净盈亏: {best['净盈亏']:.2f}元, 交易 {best['次数']}次, 胜率 {best['胜率']:.1f}%)")
                macd_buy_mode = best["买入"]
                macd_sell_mode = best["卖出"]
                macd_sl = best["止损"]
                macd_tp = best["止盈"]

        # ================== 模式C AI 寻优（升级版） ==================
        if strategy_mode.startswith("模式C") and ai_optimize:
            close_np = df['close'].values
            open_np = df['open'].values
            high_np = df['high'].values
            low_np = df['low'].values
            vol_np = df['volume'].values
            vol_ma20_np = df['vol_ma20'].values
            ma5_np = df['ma5'].values
            ma20_np = df['ma20'].values
            ma60_np = df['ma60'].values
            pct_chg_np = df['pct_chg'].values
            is_yang_np = close_np > open_np
            is_big_yin_np = (pct_chg_np <= -5.0) & (vol_np > vol_ma20_np * 1.5)
            n = len(df)
            
            # 预计算不同周期的MA5斜率
            slopes = {}
            for sn in [2, 3, 5]:
                ma5_prev = df['ma5'].shift(sn).values
                slopes[sn] = (ma5_np - ma5_prev) / (ma5_prev + 1e-9) * 100
            
            # 趋势状态：MA20<MA60 且 MA20向下 -> 下跌通道
            ma20_prev5 = df['ma20'].shift(5).values
            ma20_slope = (ma20_np - ma20_prev5) / (ma20_prev5 + 1e-9) * 100
            downtrend_np = (ma20_np < ma60_np) & (ma20_slope < 0)
            
            # 反包条件预计算：今天阳线、收盘>昨收、昨天在MA5下或附近、今天站上MA5
            ma5_prev = df['ma5'].shift(1).values
            close_prev = df['close'].shift(1).values
            fengbao_base = (close_np > open_np) & (close_np > close_prev) & (close_prev <= ma5_prev * 1.01) & (close_np > ma5_np)

            results_c = []
            buy_modes_c = ["站上MA5且斜率向上", "回踩MA5不破且斜率向上", "阳线反包站上MA5"]
            slope_n_list = [2, 3, 5]
            slope_th_list = [-0.2, 0.0, 0.2]
            tol_list = [0.5, 1.0]
            confirm_list = [1, 2]
            trail_list = [4.0, 7.0]
            sl_list_c = [-4.0, -7.0]
            yin_list = [True, False]
            cooldown_days = 3
            
            for b_mode in buy_modes_c:
                for sn in slope_n_list:
                    sl_arr = slopes[sn]
                    for s_th in slope_th_list:
                        for tol in tol_list:
                            for conf in confirm_list:
                                for trail in trail_list:
                                    for sl_c in sl_list_c:
                                        for use_yin in yin_list:
                                            in_pos = False
                                            ep = 0
                                            max_p = 0
                                            below_cnt = 0
                                            last_exit_i = -999
                                            total_profit = 0
                                            win_c = 0
                                            trade_c = 0
                                            sum_win = 0
                                            sum_loss = 0
                                            
                                            for i in range(30, n):
                                                c_i = close_np[i]
                                                o_i = open_np[i]
                                                l_i = low_np[i]
                                                m5 = ma5_np[i]
                                                sl_val = sl_arr[i]
                                                
                                                if not in_pos:
                                                    if i - last_exit_i < cooldown_days:
                                                        continue
                                                    if np.isnan(m5) or np.isnan(sl_val):
                                                        continue
                                                    bias = (c_i - m5) / (m5 + 1e-9) * 100
                                                    if bias >= 8.0:
                                                        continue
                                                    # 下跌通道严控：必须放量且斜率>0
                                                    if downtrend_np[i]:
                                                        if not (vol_np[i] > vol_ma20_np[i] * 1.2 and sl_val > 0):
                                                            continue
                                                    if sl_val < s_th:
                                                        continue
                                                    sig = False
                                                    if b_mode == "站上MA5且斜率向上":
                                                        if c_i > m5: sig = True
                                                    elif b_mode == "回踩MA5不破且斜率向上":
                                                        if l_i <= m5 * 1.01 and c_i > m5: sig = True
                                                    else:
                                                        if fengbao_base[i] and vol_np[i] > vol_ma20_np[i] * 1.0: sig = True
                                                    if sig:
                                                        in_pos = True
                                                        ep = c_i
                                                        max_p = c_i
                                                        below_cnt = 0
                                                else:
                                                    if high_np[i] > max_p: max_p = high_np[i]
                                                    pct = (c_i - ep) / ep * 100
                                                    if c_i < m5 * (1 - tol/100):
                                                        below_cnt += 1
                                                    else:
                                                        below_cnt = 0
                                                    
                                                    sig = False
                                                    if pct <= sl_c: sig = True
                                                    if max_p > ep and (c_i - max_p) / max_p * 100 <= -trail: sig = True
                                                    if conf == 1 and c_i < m5 * (1 - tol/100): sig = True
                                                    if conf == 2 and below_cnt >= 2: sig = True
                                                    if use_yin and is_yang_np[i-1] and (not is_yang_np[i]) and c_i < m5 * 1.02: sig = True
                                                    if is_big_yin_np[i]: sig = True
                                                    if max_p > ep * 1.05 and c_i < ep: sig = True
                                                    
                                                    if sig:
                                                        in_pos = False
                                                        last_exit_i = i
                                                        buy_cost = ep * trade_lots * 100 * (1 + buy_fee/100)
                                                        sell_rev = c_i * trade_lots * 100 * (1 - sell_fee/100)
                                                        prof = sell_rev - buy_cost
                                                        total_profit += prof
                                                        trade_c += 1
                                                        if prof > 0:
                                                            win_c += 1
                                                            sum_win += prof
                                                        else:
                                                            sum_loss += abs(prof)
                                            
                                            if trade_c > 0:
                                                wr = win_c / trade_c * 100
                                                pnl_r = (sum_win / win_c) / (sum_loss / (trade_c - win_c)) if (win_c > 0 and trade_c > win_c and sum_loss > 0) else 0
                                                avg_p = total_profit / trade_c
                                                # 惩罚高频白干：每多一次交易扣25元要求
                                                score_c = total_profit - trade_c * 25
                                                results_c.append({
                                                    "评分": score_c, "净盈亏": total_profit, "胜率": wr, "盈亏比": pnl_r,
                                                    "次数": trade_c, "平均每笔": avg_p,
                                                    "买入": b_mode, "斜率周期": sn, "斜率阈值": s_th,
                                                    "容差": tol, "确认": conf, "移动止盈": trail, "止损": sl_c, "首阴卖": use_yin
                                                })
                                                
            results_c.sort(key=lambda x: x["评分"], reverse=True)
            if results_c:
                opt_top5 = results_c[:5]
                best_c = results_c[0]
                st.success(f"🎯 **模式C AI寻优完成（前5名已列出）！** 买入【{best_c['买入']}】 斜率{best_c['斜率周期']}日>{best_c['斜率阈值']}% | 容差【{best_c['容差']}%】确认【{best_c['确认']}天】 移动止盈【{best_c['移动止盈']}%】 止损【{best_c['止损']}%】 首阴卖【{best_c['首阴卖']}】 (净盈亏: {best_c['净盈亏']:.2f}元, 交易 {best_c['次数']}次, 平均每笔 {best_c['平均每笔']:.2f}元, 胜率 {best_c['胜率']:.1f}%)")
                c_buy_mode = best_c["买入"]
                c_slope_n = best_c["斜率周期"]
                c_slope_th = best_c["斜率阈值"]
                c_tol = best_c["容差"]
                c_confirm = best_c["确认"]
                c_trail = best_c["移动止盈"]
                c_sl = best_c["止损"]
                c_use_yin = best_c["首阴卖"]
                c_cooldown = cooldown_days
                c_trend_filter = True

        # ================== 最终参数回测 ==================
        df['ma5_slope'] = (df['ma5'] - df['ma5'].shift(c_slope_n)) / (df['ma5'].shift(c_slope_n) + 1e-9) * 100
        ma20_prev5 = df['ma20'].shift(5)
        ma20_slope = (df['ma20'] - ma20_prev5) / (ma20_prev5 + 1e-9) * 100
        downtrend_series = (df['ma20'] < df['ma60']) & (ma20_slope < 0)
        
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
        below_cnt = 0
        last_exit_pos = -999
        
        for i in range(30, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]
            
            if not in_position:
                buy_signal = False
                if strategy_mode.startswith("模式A"):
                    if (not pd.isna(row['profit_ratio']) and
                        row['volume'] > row['vol_ma20'] * vol_ratio and 
                        row['close'] > row[f'ma{ma_days}'] and 
                        row['pct_3d'] > pct_filter and
                        row['profit_ratio'] > profit_threshold):
                        buy_signal = True
                elif strategy_mode.startswith("模式B"):
                    if macd_buy_mode == "MACD金叉 (DIF上穿DEA)":
                        if prev_row['dif'] <= prev_row['dea'] and row['dif'] > row['dea']: buy_signal = True
                    elif macd_buy_mode == "MACD绿柱缩短":
                        if row['macd_hist'] < 0 and row['macd_hist'] > prev_row['macd_hist']: buy_signal = True
                else:
                    # 模式C 最终回测
                    if i - last_exit_pos >= c_cooldown:
                        bias = (row['close'] - row['ma5']) / (row['ma5'] + 1e-9) * 100
                        if (not pd.isna(row['ma5_slope']) and row['ma5_slope'] >= c_slope_th and bias < c_bias_max):
                            trend_allow = True
                            if c_trend_filter and downtrend_series.iloc[i]:
                                trend_allow = (row['volume'] > row['vol_ma20'] * 1.2 and row['ma5_slope'] > 0)
                            if trend_allow:
                                if c_buy_mode == "站上MA5且斜率向上":
                                    if row['close'] > row['ma5']: buy_signal = True
                                elif c_buy_mode == "回踩MA5不破且斜率向上":
                                    if row['low'] <= row['ma5'] * 1.01 and row['close'] > row['ma5']: buy_signal = True
                                else:
                                    # 阳线反包站上MA5
                                    if (row['close'] > row['open'] and row['close'] > prev_row['close'] and 
                                        prev_row['close'] <= prev_row['ma5'] * 1.01 and row['close'] > row['ma5'] and
                                        row['volume'] > row['vol_ma20'] * 1.0):
                                        buy_signal = True

                if buy_signal:
                    in_position = True
                    entry_price = row['close']
                    entry_date = row.name
                    max_price_since_entry = entry_price
                    below_cnt = 0
                    
            else:
                max_price_since_entry = max(max_price_since_entry, row['high'])
                hold_days_count = (row.name - entry_date).days if freq_code=="d" else i - df.index.get_loc(entry_date)
                pct_change = (row['close'] - entry_price) / entry_price * 100
                
                sell_signal = False
                
                if strategy_mode.startswith("模式A"):
                    if sl_mode == "固定比例止损" and pct_change <= stop_loss: sell_signal = True
                    if sl_mode == "移动止损 (回落5%)" and (row['close'] - max_price_since_entry) / max_price_since_entry * 100 <= -5: sell_signal = True
                    if tp_mode == "固定比例止盈" and pct_change >= take_profit: sell_signal = True
                    if tp_mode == "移动止盈 (回落3%)" and (row['close'] - max_price_since_entry) / max_price_since_entry * 100 <= -3 and max_price_since_entry > entry_price * 1.05: sell_signal = True
                    if hold_days_count >= hold_days: sell_signal = True
                elif strategy_mode.startswith("模式B"):
                    if pct_change <= macd_sl: sell_signal = True
                    if pct_change >= macd_tp: sell_signal = True
                    if macd_sell_mode == "MACD死叉 (DIF下穿DEA)":
                        if prev_row['dif'] >= prev_row['dea'] and row['dif'] < row['dea']: sell_signal = True
                    elif macd_sell_mode == "MACD红柱缩短":
                        if row['macd_hist'] > 0 and row['macd_hist'] < prev_row['macd_hist']: sell_signal = True
                    check_ma = best_ma_defend if best_ma_defend else 5
                    if row['close'] < row[f'ma{check_ma}']: sell_signal = True
                else:
                    if row['close'] < row['ma5'] * (1 - c_tol/100):
                        below_cnt += 1
                    else:
                        below_cnt = 0
                    
                    if pct_change <= c_sl: sell_signal = True
                    if max_price_since_entry > entry_price and (row['close'] - max_price_since_entry) / max_price_since_entry * 100 <= -c_trail: sell_signal = True
                    if c_confirm == 1 and row['close'] < row['ma5'] * (1 - c_tol/100): sell_signal = True
                    if c_confirm == 2 and below_cnt >= 2: sell_signal = True
                    if c_use_yin and (prev_row['close'] > prev_row['open']) and (row['close'] < row['open']) and row['close'] < row['ma5'] * 1.02: sell_signal = True
                    if c_use_big_yin and row['pct_chg'] <= -5.0 and row['volume'] > row['vol_ma20'] * 1.5: sell_signal = True
                    if c_use_shadow and (row['high'] - max(row['open'], row['close'])) / (row['close'] + 1e-9) > 0.03: sell_signal = True
                    if c_use_breakeven and max_price_since_entry > entry_price * 1.05 and row['close'] < entry_price: sell_signal = True
                
                if sell_signal:
                    trades.append(pct_change)
                    in_position = False
                    last_exit_pos = i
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
            'strategy_mode': strategy_mode, 'best_ma_defend': best_ma_defend,
            'opt_top5': opt_top5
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
    opt_top5 = data.get('opt_top5')

    if 'is_fullscreen' not in st.session_state:
        st.session_state['is_fullscreen'] = False

    # 展示AI寻优前5名
    if opt_top5:
        with st.expander("🏆 查看 AI 寻优前 5 名参数组合（含次数/平均每笔，防高频白干）", expanded=True):
            st.dataframe(pd.DataFrame(opt_top5), use_container_width=True, hide_index=True)

    sys_amounts = []
    for i, tr in enumerate(trade_records):
        buy_cost = tr['buy_price'] * trade_lots * 100 * (1 + buy_fee)
        sell_revenue = tr['sell_price'] * trade_lots * 100 * (1 - sell_fee)
        tr['profit_amt'] = sell_revenue - buy_cost
        tr['hold_days'] = (tr['sell_date'] - tr['buy_date']).days
        tr['seq'] = i + 1
        sys_amounts.append(tr['profit_amt'])

    my_real_trades = []
    current_buy = None
    if final_trades_text:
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
                        sort_order = 0 if typ in ['买', 'B', 'b'] else 1
                        parsed_raw.append({'date': d, 'type': typ, 'price': p, 'lots': lots, 'sort': sort_order})
                except: pass
        
        parsed_raw.sort(key=lambda x: (x['date'], x['sort']))
        
        seq = 1
        for item in parsed_raw:
            if item['type'] in ['买', 'B', 'b']:
                current_buy = item
            elif item['type'] in ['卖', 'S', 's']:
                if current_buy:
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
                        s_date_str = "持仓中" if not tr['sell_date'] else tr['sell_date']
                        s_price_str = "未卖出" if not tr['sell_price'] else f"{tr['sell_price']:.2f}"
                        profit_str = "浮动盈亏" if not tr['sell_date'] else f"{tr['profit_amt']:+.2f}元"
                        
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
        
        fig.add_trace(go.Scatter(x=df.index, y=df['ma5'], line=dict(color='#a371f7', width=1.5), name='MA5'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma10'], line=dict(color='#db61a2', width=1.2), name='MA10'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma20'], line=dict(color='#d29922', width=1.2), name='MA20'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma60'], line=dict(color='#58a6ff', width=1.2), name='MA60'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma120'], line=dict(color='#7d8590', width=1.5), name='MA120'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['ma250'], line=dict(color='#e3b341', width=1.5), name='MA250'), row=1, col=1)
        
        if best_ma_defend and strategy_mode.startswith("模式B"):
            fig.add_trace(go.Scatter(
                x=df.index, y=df[f'ma{best_ma_defend}'], 
                line=dict(color='#00ffff', width=2.5, dash='dash'),
                name=f'最优防守线(MA{best_ma_defend})'
            ), row=1, col=1)

        # 系统色带
        if trade_records and band_mode in ["全部显示", "仅显示系统测试"]:
            for tr in trade_records:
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

        # 真实色带
        if my_real_trades and band_mode in ["全部显示", "仅显示我的实盘"]:
            for tr in my_real_trades:
                if tr['sell_date']: 
                    color = 'rgba(248, 81, 73, 0.2)' if tr['pct'] > 0 else 'rgba(63, 185, 80, 0.2)'
                    fig.add_shape(type="rect",
                        x0=tr['buy_date'], y0=0, x1=tr['sell_date'], y1=1,
                        xref="x", yref="paper", fillcolor=color, opacity=1, layer="below", line_width=0)
                else: 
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
        
            if my_buy_dates:
                fig.add_trace(go.Scatter(x=my_buy_dates, y=my_buy_y, mode='markers+text',
                    marker=dict(symbol='circle', size=12, color='#d29922' if any(t['is_t'] for t in my_real_trades) else '#f85149'),
                    text=my_buy_text, textposition='bottom center',
                    textfont=dict(color='#f85149', size=14, weight='bold'),
                    hovertext=my_buy_hover, hoverinfo='text', name='我的买入', showlegend=False), row=1, col=1)
                
            if my_sell_dates:
                fig.add_trace(go.Scatter(x=my_sell_dates, y=my_sell_y, mode='markers+text',
                    marker=dict(symbol='circle', size=12, color='#3fb950'),
                    text=my_sell_text, textposition='top center',
                    textfont=dict(color='#3fb950', size=14, weight='bold'),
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
