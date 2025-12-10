import streamlit as st
import time

# --- 1. 디자인 및 설정 ---
st.set_page_config(page_title="안심 키오스크 연습장", layout="wide")

st.markdown("""
<style>
    /* [배경] 칠판 같은 차분한 녹색 */
    .stApp { background-color: #2E4E3F; }
    
    /* [글씨] 흰색으로 통일 */
    h1, h2, h3, p, label, span, div, .stMarkdown, .stRadio { color: #ffffff !important; }

    /* [박스 디자인] */
    div[data-baseweb="tab-list"], div.stButton > button {
        background-color: #3B6050 !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        color: white !important;
    }

    /* [버튼 스타일] */
    div.stButton > button:first-child {
        font-size: 22px !important;
        height: 3.5em !important;
        border-radius: 12px;
        margin-bottom: 10px;
    }
    div.stButton > button:hover {
        background-color: #4EA07D !important;
        border-color: #ffffff !important;
    }

    /* [미션 박스] */
    .mission-box {
        background-color: #FFD700;
        color: #000000 !important;
        padding: 20px;
        border-radius: 15px;
        font-size: 22px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 20px;
        line-height: 1.6;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
    }
    .mission-text { color: #000000 !important; }

    /* [안심 문구 박스] */
    .safe-notice {
        background-color: rgba(255, 255, 255, 0.2);
        border: 2px solid #81C784;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 20px;
        color: #A5D6A7 !important;
        font-weight: bold;
    }
    
    /* [메모 박스 (인트로/엔딩)] */
    .intro-card {
        background-color: #ffffff;
        padding: 40px;
        border-radius: 20px;
        text-align: center;
        margin-top: 50px;
        margin-bottom: 30px;
        box-shadow: 0px 10px 20px rgba(0,0,0,0.5);
    }
    .intro-text {
        color: #2E4E3F !important; /* 글씨는 짙은 녹색 */
        font-size: 30px !important;
        font-weight: bold;
        line-height: 1.5;
    }

    /* [성적표 디자인] */
    .result-card {
        background-color: rgba(0, 0, 0, 0.3);
        padding: 20px;
        border-radius: 15px;
        border: 2px solid #ffffff;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎓 영어와 함께 배우는 키오스크")

# --- 2. 상태(변수) 초기화 ---
if 'cart' not in st.session_state: st.session_state.cart = []
if 'page' not in st.session_state: st.session_state.page = "intro" # 시작은 인트로
if 'intro_step' not in st.session_state: st.session_state.intro_step = 0
if 'ending_step' not in st.session_state: st.session_state.ending_step = 0 # 엔딩 단계
if 'order_type' not in st.session_state: st.session_state.order_type = ""
if 'level' not in st.session_state: st.session_state.level = 1
if 'point_done' not in st.session_state: st.session_state.point_done = False
if 'receipt_done' not in st.session_state: st.session_state.receipt_done = False

# --- 3. 레벨별 미션 데이터 ---
missions = {
    1: "가게 안에서 드시고 가세요.<br>주문 방식: <b>'매장 식사(Eat In)'</b><br>메뉴: <b>'따뜻한(Hot) 아메리카노'</b> 1잔",
    2: "집에 가져가서 드세요.<br>주문 방식: <b>'포장하기(Take Out)'</b><br>메뉴: <b>'차가운(Ice) 카페라떼'</b> 1잔",
    3: "가게 안에서 친구와 드세요.<br>주문 방식: <b>'매장 식사(Eat In)'</b><br>메뉴: <b>'따뜻한(Hot) 유자차'</b>와 <b>'치즈케이크'</b>",
    4: "[심화] 포장해서 가져가세요.<br>주문 방식: <b>'포장하기(Take Out)'</b><br>메뉴: <b>'차가운(Ice) 아메리카노'</b><br>조건: 전화번호로 <b>'포인트 적립'</b> 필수",
    5: "[마스터] 가게에서 드세요.<br>주문 방식: <b>'매장 식사(Eat In)'</b><br>메뉴: 아무거나 자유롭게<br>조건: 적립은 <b>건너뛰고</b>, <b>'현금영수증'</b> 발급받기"
}

# --- 4. 메뉴 그리기 함수 ---
def draw_menu(name, price, img_url, key_name):
    st.image(img_url, width=120)
    st.write(f"**{name}**")
    st.write(f"{price}원")
    
    menu_full_name = name
    if "케이크" not in name and "쿠키" not in name and "샌드위치" not in name:
        option = st.radio(f"{name} 옵션", ["Hot (따뜻한)", "Ice (차가운)"], key=f"opt_{key_name}", label_visibility="collapsed")
        simple_option = "Hot" if "Hot" in option else "Ice"
        menu_full_name = f"{simple_option} {name}"
    
    if st.button(f"담기", key=f"btn_{key_name}"):
        st.session_state.cart.append(menu_full_name)
        st.success(f"🛒 담기 완료!")


# ==========================================
# [화면 -1] 안내문 (Intro)
# ==========================================
if st.session_state.page == "intro":
    intro_messages = [
        "어서오세요.<br>연세카페에 오신 여러분을 환영합니다.",
        "여러분의 원활한 주문을 돕기 위해<br>5가지의 미션을 준비했어요.",
        "틀려도 괜찮습니다.<br>천천히 다시 해보면 되니까요.",
        "여러번 연습하다보면<br>어느새 자연스럽게 주문하는<br>자신을 발견할 거에요 😄",
        "자, 그럼 미션을 시작해볼까요?"
    ]
    
    current_msg = intro_messages[st.session_state.intro_step]
    
    st.markdown(f"""
    <div class="intro-card">
        <p class="intro-text">{current_msg}</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("넘어가기 (Next) ➡️", type="primary", use_container_width=True):
            if st.session_state.intro_step < len(intro_messages) - 1:
                st.session_state.intro_step += 1
                st.rerun()
            else:
                st.session_state.page = "start"
                st.rerun()

# ==========================================
# [화면 99] 엔딩 (Ending) - 새로 추가됨!
# ==========================================
elif st.session_state.page == "ending":
    ending_messages = [
        "축하합니다! 🎉<br>5개의 미션 수행을 모두 완료하셨습니다.",
        "이 연습이 키오스크와<br>친해지는 기회가 되었길 바라며...",
        "여러분들의 당당한<br>키오스크 주문을 응원합니다! 😄",
        "감사합니다.<br>- 연세카페 드림 -"
    ]
    
    current_msg = ending_messages[st.session_state.ending_step]
    
    st.markdown(f"""
    <div class="intro-card">
        <p class="intro-text">{current_msg}</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        # 마지막 메시지에서는 '처음으로' 버튼 보이기
        if st.session_state.ending_step < len(ending_messages) - 1:
            if st.button("넘어가기 (Next) ➡️", type="primary", use_container_width=True):
                st.session_state.ending_step += 1
                st.rerun()
        else:
            if st.button("처음부터 다시하기 (Restart) 🔄", type="primary", use_container_width=True):
                st.session_state.page = "intro"
                st.session_state.intro_step = 0
                st.session_state.level = 1
                st.session_state.cart = []
                st.rerun()

# ==========================================
# [화면 0] 시작 화면
# ==========================================
elif st.session_state.page == "start":
    current_mission = missions[st.session_state.level]
    st.markdown(f"""
    <div class="mission-box">
        <span class="mission-text">🔥 LEVEL {st.session_state.level} 미션<br>{current_mission}</span>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.header("👇 주문 방법을 선택해주세요")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.image("https://cdn-icons-png.flaticon.com/512/4389/4389657.png", width=120)
        if st.button("매장에서 식사 (Eat In)", key="btn_eat_in"):
            st.session_state.order_type = "매장 식사"
            st.session_state.page = "menu"
            st.rerun()
    with col_s2:
        st.image("https://cdn-icons-png.flaticon.com/512/2921/2921822.png", width=120)
        if st.button("포장하기 (Take Out)", key="btn_take_out"):
            st.session_state.order_type = "포장하기"
            st.session_state.page = "menu"
            st.rerun()

# ==========================================
# [화면 1] 메뉴 선택
# ==========================================
elif st.session_state.page == "menu":
    current_mission = missions[st.session_state.level]
    st.markdown(f"""
    <div class="mission-box">
        <span class="mission-text">🔥 LEVEL {st.session_state.level} 미션<br>{current_mission}</span>
    </div>
    """, unsafe_allow_html=True)

    st.info(f"📋 선택한 주문 방식: **{st.session_state.order_type}**")

    tab1, tab2, tab3 = st.tabs(["☕ 커피 (Coffee)", "🌿 티/에이드 (Tea)", "🥪 디저트 (Dessert)"])
    
    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1: draw_menu("아메리카노", 2000, "https://cdn-icons-png.flaticon.com/512/751/751621.png", "ame")
        with c2: draw_menu("카페라떼", 3500, "https://cdn-icons-png.flaticon.com/512/751/751615.png", "latte")
        with c3: draw_menu("바닐라라떼", 4000, "https://cdn-icons-png.flaticon.com/512/924/924514.png", "vanilla")
    
    with tab2:
        c4, c5, c6 = st.columns(3)
        with c4: draw_menu("그린티 라떼", 4500, "https://cdn-icons-png.flaticon.com/512/2668/2668478.png", "greentea")
        with c5: draw_menu("유자차", 3500, "https://cdn-icons-png.flaticon.com/512/2405/2405479.png", "yuja")
        with c6: draw_menu("레몬 에이드", 4500, "https://cdn-icons-png.flaticon.com/512/2405/2405525.png", "lemon")
        
    with tab3:
        c7, c8, c9 = st.columns(3)
        with c7: draw_menu("치즈케이크", 5000, "https://cdn-icons-png.flaticon.com/512/2682/2682455.png", "cake")
        with c8: draw_menu("초코쿠키", 2500, "https://cdn-icons-png.flaticon.com/512/541/541732.png", "cookie")
        with c9: draw_menu("햄치즈 샌드위치", 4500, "https://cdn-icons-png.flaticon.com/512/6559/6559284.png", "sand")

    st.write("---")
    st.subheader("🛒 장바구니")
    if len(st.session_state.cart) > 0:
        for item in st.session_state.cart:
            st.write(f"- {item}")
        st.write("")
        if st.button("결제 시작하기 (Order)", type="primary"):
            st.session_state.page = "point"
            st.rerun()
    else:
        st.write("메뉴를 담아주세요.")

# ==========================================
# [화면 2] 포인트 적립
# ==========================================
elif st.session_state.page == "point":
    st.header("STEP 1. 포인트 적립 (Point)")
    
    st.markdown("""
    <div class="safe-notice">
        😊 안심하세요! 연습용 프로그램입니다.<br>
        실제 개인정보는 절대 저장되지 않습니다.<br>
        아무 번호나 (예: 1234) 편하게 누르셔도 됩니다.
    </div>
    """, unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.image("https://cdn-icons-png.flaticon.com/512/3059/3059433.png", width=100)
        phone = st.text_input("휴대폰 번호 입력", placeholder="아무 번호나 입력하세요")
        if st.button("적립하기 (Save)"):
            if len(phone) >= 4:
                st.success("적립되었습니다!")
                st.session_state.point_done = True
                time.sleep(1)
                st.session_state.page = "receipt"
                st.rerun()
            else:
                st.error("번호를 입력해주세요.")
    with col_p2:
        st.write("")
        st.write("")
        if st.button("적립 안 함 (Skip)"):
            st.session_state.point_done = False
            st.session_state.page = "receipt"
            st.rerun()

# ==========================================
# [화면 3] 영수증 발급
# ==========================================
elif st.session_state.page == "receipt":
    st.header("STEP 2. 영수증 발급 (Receipt)")

    st.markdown("""
    <div class="safe-notice">
        😊 안심하세요!<br>
        개인정보 걱정 없이 아무 번호나 눌러보세요.<br>
        (예: 010-0000-0000)
    </div>
    """, unsafe_allow_html=True)

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.write("현금영수증을 발급하시겠습니까?")
        receipt_num = st.text_input("현금영수증 번호 (선택사항)", placeholder="아무 번호나 입력하세요")
        if st.button("예 (Yes)"):
             if len(receipt_num) > 0: st.session_state.receipt_done = True
             st.session_state.page = "processing"
             st.rerun()
    with col_r2:
        st.write("")
        st.write("")
        if st.button("아니오 (No)"):
             st.session_state.receipt_done = False
             st.session_state.page = "processing"
             st.rerun()

# ==========================================
# [화면 4] 최종 결제 및 성적표
# ==========================================
elif st.session_state.page == "processing":
    st.header("STEP 3. 결제 진행 (Payment)")
    
    msg = st.empty()
    msg.warning("💳 카드를 꽂아주세요...")
    bar = st.progress(0)
    for i in range(100):
        time.sleep(0.01)
        bar.progress(i+1)
    bar.empty()
    msg.empty()

    # --- 채점 로직 ---
    results = [] 
    cart = st.session_state.cart
    order_type = st.session_state.order_type
    
    if st.session_state.level == 1:
        has_ame = any("아메리카노" in item for item in cart)
        has_hot = any("Hot" in item for item in cart)
        is_eatin = (order_type == "매장 식사")
        results.append(("주문 방식이 '매장 식사(Eat In)' 인가요?", is_eatin))
        results.append(("메뉴가 '아메리카노' 인가요?", has_ame))
        results.append(("옵션이 'Hot(따뜻한)' 인가요?", has_hot))

    elif st.session_state.level == 2:
        has_latte = any("카페라떼" in item for item in cart)
        has_ice = any("Ice" in item for item in cart)
        is_takeout = (order_type == "포장하기")
        results.append(("주문 방식이 '포장하기(Take Out)' 인가요?", is_takeout))
        results.append(("메뉴가 '카페라떼' 인가요?", has_latte))
        results.append(("옵션이 'Ice(차가운)' 인가요?", has_ice))

    elif st.session_state.level == 3:
        has_yuja = any("유자차" in item for item in cart)
        has_hot_yuja = any("Hot 유자차" in item for item in cart)
        has_cake = any("치즈케이크" in item for item in cart)
        is_eatin = (order_type == "매장 식사")
        results.append(("주문 방식이 '매장 식사(Eat In)' 인가요?", is_eatin))
        results.append(("음료가 '유자차'가 맞나요?", has_yuja))
        results.append(("유자차가 'Hot(따뜻한)' 것 맞나요?", has_hot_yuja))
        results.append(("디저트 '치즈케이크'도 담았나요?", has_cake))

    elif st.session_state.level == 4:
        has_ame = any("아메리카노" in item for item in cart)
        has_ice = any("Ice" in item for item in cart)
        is_takeout = (order_type == "포장하기")
        results.append(("주문 방식이 '포장하기(Take Out)' 인가요?", is_takeout))
        results.append(("메뉴가 'Ice(차가운) 아메리카노' 인가요?", has_ame and has_ice))
        results.append(("포인트 적립을 완료했나요?", st.session_state.point_done))

    elif st.session_state.level == 5:
        is_eatin = (order_type == "매장 식사")
        results.append(("주문 방식이 '매장 식사(Eat In)' 인가요?", is_eatin))
        results.append(("포인트 적립을 '건너뛰기(Skip)' 했나요?", not st.session_state.point_done))
        results.append(("현금영수증을 '발급' 받았나요?", st.session_state.receipt_done))

    # --- 결과 집계 ---
    total_checks = len(results)
    success_count = sum(1 for _, is_success in results if is_success)
    is_all_passed = (total_checks == success_count)

    # --- 화면 출력 ---
    st.markdown(f"""
    <div class="result-card">
        <h2 style="text-align:center; color: #FFD700 !important;">📊 주문 결과표</h2>
        <h1 style="text-align:center; font-size: 50px;">{success_count} / {total_checks} 성공</h1>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.subheader("📝 상세 체크리스트")
    
    for desc, is_success in results:
        if is_success: st.success(f"✅ {desc}")
        else: st.error(f"❌ {desc}")

    st.write("---")

    if is_all_passed:
        st.balloons()
        st.info("참 잘하셨습니다! 완벽해요.")
        if st.session_state.level < 5:
            if st.button(f"🚀 다음 단계 (LEVEL {st.session_state.level + 1}) 도전하기", type="primary"):
                st.session_state.level += 1
                st.session_state.cart = []
                st.session_state.page = "start"
                st.session_state.order_type = ""
                st.session_state.point_done = False
                st.session_state.receipt_done = False
                st.rerun()
        else:
            # 마지막 레벨 성공 시 -> 엔딩 화면으로 이동 버튼 표시
            st.success("🏆 모든 단계를 마스터하셨습니다!")
            if st.button("수료증 확인하러 가기 🎓", type="primary"):
                st.session_state.page = "ending"
                st.session_state.ending_step = 0
                st.rerun()
    else:
        st.warning("아쉽게도 틀린 부분이 있네요. 다시 시도해보세요!")
        if st.button("다시 도전하기"):
            st.session_state.cart = []
            st.session_state.page = "start"
            st.session_state.order_type = ""
            st.session_state.point_done = False
            st.session_state.receipt_done = False
            st.rerun()