import streamlit as st
import json, os, random

# ---------------- Config ----------------
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
PROBLEMS_FILE = os.path.join(DATA_DIR, "problems.json")

os.makedirs(DATA_DIR, exist_ok=True)

# ---------------- Utility ----------------
def load_json(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def find_user(user_id):
    users = load_json(USERS_FILE)
    for u in users:
        if u["id"] == user_id:
            return u
    return None

def user_id_from(grade, cls, number, name):
    return f"{grade}-{cls}-{number}-{name}"

# ---------------- Session ----------------
if "auth" not in st.session_state:
    st.session_state.auth = {"logged_in": False, "user_id": None, "is_admin": False}

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "login"

if "agreed" not in st.session_state:
    st.session_state.agreed = False

# ---------------- Load current user ----------------
current_user = None
if st.session_state.auth["is_admin"]:
    current_user = {"id":"admin","name":"관리자","is_admin":True}
elif st.session_state.auth["logged_in"]:
    current_user = find_user(st.session_state.auth["user_id"])
    if not current_user:
        st.error("사용자 정보 없음. 다시 로그인하세요.")
        st.session_state.auth={"logged_in":False,"user_id":None,"is_admin":False}
        st.session_state.nav_page="login"
        st.rerun()

# ---------------- Navigation ----------------
st.sidebar.title("메뉴")
menu = ["login","signup","home","solve","admin"]
choice = st.sidebar.radio("페이지 선택", menu, index=menu.index(st.session_state.nav_page))
st.session_state.nav_page = choice

# ---------------- Agreement (always first) ----------------
if not st.session_state.agreed:
    st.subheader("📢 수습중")
    st.write("문제를 만들고 있습니다. 대기하여 주세요.")
    if st.button("동의"):
        st.session_state.agreed = True
        st.rerun()
    st.stop()

# ---------------- Login ----------------
if choice=="login":
    st.title("로그인")

    user_id = st.text_input("ID (예: 5-3-23-홍길동)")
    pw = st.text_input("비밀번호", type="password")

    if st.button("로그인"):
        if user_id=="admin" and pw=="admin":
            st.session_state.auth={"logged_in":True,"user_id":"admin","is_admin":True}
            st.session_state.nav_page="admin"
            st.success("관리자 로그인 성공")
            st.rerun()
        else:
            u = find_user(user_id)
            if u and u["password"]==pw:
                st.session_state.auth={"logged_in":True,"user_id":u["id"],"is_admin":False}
                st.session_state.nav_page="home"
                st.success("로그인 성공")
                st.rerun()
            else:
                st.error("로그인 실패")

    if st.button("회원가입"):
        st.session_state.nav_page="signup"
        st.rerun()

# ---------------- Signup ----------------
elif choice=="signup":
    st.title("회원가입")
    grade = st.text_input("학년")
    cls = st.text_input("반")
    number = st.text_input("번호")
    name = st.text_input("이름")
    pw = st.text_input("비밀번호", type="password")
    phone = st.text_input("전화번호")

    if st.button("가입"):
        uid = user_id_from(grade,cls,number,name)
        users = load_json(USERS_FILE)
        if find_user(uid):
            st.error("이미 가입된 사용자입니다.")
        else:
            users.append({
                "id":uid,"grade":grade,"class":cls,"number":number,
                "name":name,"password":pw,"phone":phone
            })
            save_json(USERS_FILE,users)
            st.success("가입 성공! 로그인하세요.")
            st.session_state.nav_page="login"
            st.rerun()

# ---------------- Home ----------------
elif choice=="home":
    if not current_user:
        st.warning("로그인이 필요합니다.")
        st.session_state.nav_page="login"
        st.rerun()

    st.title(f"안녕하세요, {current_user['name']}님 👋")
    st.write("원하는 메뉴를 선택하세요.")

# ---------------- Solve ----------------
elif choice=="solve":
    if not current_user:
        st.warning("로그인이 필요합니다.")
        st.session_state.nav_page="login"
        st.rerun()

    st.title("문제 풀기")
    problems = load_json(PROBLEMS_FILE)
    if not problems:
        st.info("등록된 문제가 없습니다.")
    else:
        q = random.choice(problems)
        st.subheader(q["title"])
        st.write(q["question"])
        answer = st.text_input("답 입력")

        if st.button("제출"):
            if answer.strip()==q["answer"].strip():
                st.success("정답! 🎉")
                st.balloons()
            else:
                st.error("틀렸습니다.")

# ---------------- Admin ----------------
elif choice=="admin":
    if not st.session_state.auth["is_admin"]:
        st.error("관리자만 접근 가능합니다.")
        st.session_state.nav_page="login"
        st.rerun()

    st.title("문제 관리자")

    st.subheader("새 문제 등록")
    title = st.text_input("문제 제목")
    question = st.text_area("문제 내용")
    answer = st.text_input("정답")

    if st.button("문제 추가"):
        problems = load_json(PROBLEMS_FILE)
        problems.append({"title":title,"question":question,"answer":answer})
        save_json(PROBLEMS_FILE,problems)
        st.success("문제 추가 완료")

    st.markdown("---")
    st.subheader("등록된 문제 목록")
    problems = load_json(PROBLEMS_FILE)
    for p in problems:
        st.write(f"{p['title']} | {p['question']} → 정답:{p['answer']}")
