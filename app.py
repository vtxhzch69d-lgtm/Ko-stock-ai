import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

# 페이지 기본 설정
st.set_page_config(page_title="K.O's MASTER AI", layout="wide", page_icon="🛡️")

# --- 스타일 (깔끔한 UI) ---
st.markdown("""
<style>
    .big-font { font-size:20px !important; font-weight: bold; }
    .action-box { padding: 15px; border-radius: 10px; background-color: #262730; margin-bottom: 10px; border-left: 5px solid #00CC96; }
    .rescue-box { padding: 15px; border-radius: 10px; background-color: #3D0000; margin-bottom: 10px; border-left: 5px solid #FF4B4B; }
    .reason-box { background-color: #1E2D24; padding: 15px; border-radius: 10px; border-left: 5px solid #FED330; margin-bottom: 20px; }
    /* 모바일 가독성 조정 */
    @media (max-width: 768px) {
        .big-font { font-size:16px !important; }
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ 2026 K.O's Master Quant")
st.caption("🔴 AI 분석 근거(Why) + 3단계 자금 전략(How) 통합 시스템 (Real-time Server)")

# --- 사이드바: 자금 설정 ---
st.sidebar.header("💰 자금 운용 설정")
total_money = st.sidebar.number_input("총 투자 원금 (원)", value=10000000, step=1000000)

# K.O의 황금 비율 (35% 현금 룰)
reserve_total = total_money * 0.35
rescue_fund = reserve_total * 0.70
mental_fund = reserve_total * 0.30
active_fund = total_money * 0.65

st.sidebar.markdown("---")
st.sidebar.subheader("📊 자금 배분 현황")
st.sidebar.info(f"⚔️ 공격 자금 (65%): {active_fund:,.0f}원")
st.sidebar.error(f"🚑 구조대 자금 (24.5%): {rescue_fund:,.0f}원\n(주가 -15% 폭락 시 투입)")
st.sidebar.warning(f"🧘 심리 안정금 (10.5%): {mental_fund:,.0f}원\n(절대 건드리지 않음)")

st.sidebar.markdown("---")
months = st.sidebar.number_input("예측 기간 (개월)", min_value=1, max_value=24, value=6)
ticker_input = st.text_input("종목 티커 (예: 005380, TSLA)", value="005380")

# 환율 계산 함수 (캐싱 적용으로 속도 향상)
@st.cache_data(ttl=3600) # 1시간마다 갱신
def get_exchange_rate():
    try:
        return yf.Ticker("KRW=X").history(period="1d")['Close'].iloc[-1]
    except:
        return 1450.0

if st.button("🚀 AI 풀-코스 분석 실행"):
    with st.spinner('증권사 서버 접속 및 AI 분석 중...'):
        try:
            ticker = ticker_input
            is_usa = False
            
            # 티커 처리 (숫자면 한국주식 .KS 추가)
            if not ticker.isdigit():
                is_usa = True
            else:
                ticker += ".KS"

            stock = yf.Ticker(ticker)
            hist = stock.history(period="1y")
            info = stock.info
            
            if hist.empty:
                st.error("🚨 데이터를 찾을 수 없습니다. 티커를 확인해주세요.")
            else:
                curr_price = hist['Close'].iloc[-1]
                name = info.get('shortName', ticker)
                
                # 환율 적용
                ex_rate = get_exchange_rate() if is_usa else 1.0
                curr_price_krw = curr_price * ex_rate

                # --- 1. AI 근거 분석 (Why?) ---
                reasons = []
                
                # (1) 추세 (20일선)
                ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
                if curr_price > ma20:
                    reasons.append("📈 **[추세]** 주가가 20일 이동평균선 위에 있어 상승 힘이 좋습니다.")
                else:
                    reasons.append("📉 **[추세]** 단기적으로 주가가 눌려있어 조정 구간입니다.")

                # (2) 위치 (고점 대비)
                high_52 = hist['High'].max()
                if curr_price >= high_52 * 0.9:
                    reasons.append("🔥 **[모멘텀]** 신고가 뚫기 직전! 매수세가 아주 뜨겁습니다.")
                elif curr_price <= high_52 * 0.7:
                    reasons.append("❄️ **[가격]** 고점 대비 많이 싸졌습니다. 저가 매수 기회입니다.")
                else:
                    reasons.append("⚖️ **[위치]** 적당한 가격대에서 눈치 싸움 중입니다.")

                # (3) 재무 (돈 잘 버나)
                if info.get('netIncomeToCommon', 0) > 0:
                    reasons.append("💰 **[실적]** 흑자 기업입니다. 망할 걱정 없는 튼튼한 회사입니다.")
                else:
                    reasons.append("⚠️ **[실적]** 현재 적자입니다. 미래 성장성을 믿고 투자해야 합니다.")

                # (4) 변동성 (위험도)
                volatility = hist['Close'].pct_change().std() * np.sqrt(20)
                if volatility > 0.1: # 변동성 큼
                    reasons.append("🎢 **[위험]** 등락폭이 큽니다. 분할 매수 원칙을 꼭 지키세요.")
                else:
                    reasons.append("🛡️ **[안정]** 주가 움직임이 얌전해서 마음 편한 주식입니다.")

                # --- 2. 자금 전략 수립 (How?) ---
                gap_1 = volatility * 0.5
                gap_2 = volatility * 1.0
                
                target_1 = curr_price
                target_2 = curr_price * (1 - gap_1)
                target_3 = curr_price * (1 - gap_2)
                rescue_price = curr_price * 0.85

                buy_1_amt = active_fund * 0.3
                buy_2_amt = active_fund * 0.3
                buy_3_amt = active_fund * 0.4

                # --- 3. 미래 시뮬레이션 ---
                days = months * 30
                simulations = []
                # 기본 성장률 가정
                drift = 0.1 if info.get('netIncomeToCommon', 0) > 0 else -0.05
                
                for _ in range(50):
                    prices = [curr_price]
                    for _ in range(days):
                        change = np.random.normal(drift/365, volatility/np.sqrt(20))
                        prices.append(prices[-1] * (1 + change))
                    simulations.append(prices)
                
                avg_line = np.mean(simulations, axis=0)
                profit_pct = (avg_line[-1] - curr_price) / curr_price * 100

                # --- 4. 결론 추가 ---
                if profit_pct > 10: reasons.append("🤖 **[AI 결론]** 상승 여력이 충분합니다. (매수 추천)")
                elif profit_pct < -10: reasons.append("🤖 **[AI 결론]** 당분간 하락이 예상됩니다. (관망 추천)")
                else: reasons.append("🤖 **[AI 결론]** 완만한 흐름이 예상되니 모아가세요.")

                # --- 화면 출력 ---
                col1, col2 = st.columns([1, 1.5])
                
                with col1:
                    st.subheader(f"🏷️ {name}")
                    curr_text = f"${curr_price:,.2f}" if is_usa else f"{curr_price:,.0f}원"
                    st.metric("현재가", curr_text, f"{profit_pct:+.1f}% (AI 예측)")
                    if is_usa: st.caption(f"🇰🇷 환산: {curr_price_krw:,.0f}원")
                    
                    st.write("---")
                    st.markdown("### 🗓️ AI 매수 스케줄")
                    
                    p1 = f"${target_1:,.2f}" if is_usa else f"{target_1:,.0f}원"
                    st.markdown(f'<div class="action-box"><b>1차 매수 (지금)</b><br>가격: {p1}<br>금액: {buy_1_amt:,.0f}원</div>', unsafe_allow_html=True)
                    
                    p2 = f"${target_2:,.2f}" if is_usa else f"{target_2:,.0f}원"
                    st.markdown(f'<div class="action-box"><b>2차 매수 (조정)</b><br>가격: {p2}<br>금액: {buy_2_amt:,.0f}원</div>', unsafe_allow_html=True)
                    
                    p3 = f"${target_3:,.2f}" if is_usa else f"{target_3:,.0f}원"
                    st.markdown(f'<div class="action-box"><b>3차 매수 (눌림목)</b><br>가격: {p3}<br>금액: {buy_3_amt:,.0f}원</div>', unsafe_allow_html=True)

                    r_price = f"${rescue_price:,.2f}" if is_usa else f"{rescue_price:,.0f}원"
                    st.markdown(f'<div class="rescue-box" style="color:white;"><b>🚑 SOS 구조대 (-15%)</b><br>가격: {r_price} 도달 시<br><b>{rescue_fund:,.0f}원</b> 전격 투입!</div>', unsafe_allow_html=True)

                with col2:
                    st.subheader("📝 AI 5줄 핵심 분석 (Why?)")
                    summary_html = "".join([f"<p>{r}</p>" for r in reasons])
                    st.markdown(f'<div class="reason-box">{summary_html}</div>', unsafe_allow_html=True)

                    st.subheader("📈 전략 차트")
                    fig = go.Figure()
                    future_dates = [hist.index[-1] + timedelta(days=i) for i in range(days + 1)]
                    fig.add_trace(go.Scatter(x=future_dates, y=avg_line, mode='lines', name='AI 예측', line=dict(color='#00FF00', width=3)))
                    fig.add_trace(go.Scatter(x=hist.index, y=hist['Close'], mode='lines', name='현재 주가', line=dict(color='white')))
                    
                    fig.add_hline(y=target_2, line_dash="dot", line_color="#00CC96", annotation_text="2차 매수")
                    fig.add_hline(y=rescue_price, line_dash="dash", line_color="#FF4B4B", annotation_text="구조대 투입")

                    curr_sym = "$" if is_usa else "원"
                    fig.update_layout(height=500, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117', font=dict(color='white'), title=f"{name} 시나리오 ({curr_sym})")
                    st.plotly_chart(fig, use_container_width=True)

        except Exception as e:
            st.error(f"오류 발생: {e}")
