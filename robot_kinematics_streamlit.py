import math
import streamlit as st

CART, CYL, SPH = "Cartesian Robot", "Cylindrical Robot", "Spherical Robot"
ROBOTS = {
    CART: ("d1 (X)", "d2 (Y)", "d3 (Z)"),
    CYL: ("θ (deg)", "r", "z"),
    SPH: ("θ (deg)", "φ (deg)", "r"),
}
XYZ = ("x", "y", "z")


def checked(robot, values):
    if robot not in ROBOTS:
        raise ValueError("Unknown robot type.")
    values = tuple(map(float, values))
    if len(values) != 3 or not all(map(math.isfinite, values)):
        raise ValueError("Enter three finite numbers.")
    return values


def sincos(deg):
    angle = math.remainder(deg, 360)
    if angle == 0:
        return 0., 1.
    if abs(angle) == 180:
        return 0., -1.
    if abs(angle) == 90:
        return math.copysign(1., angle), 0.
    t = math.radians(angle)
    return math.sin(t), math.cos(t)


def forward(robot, p):
    a, b, c = checked(robot, p)
    if robot == CART:
        return a, b, c
    r = b if robot == CYL else c
    if r < 0:
        raise ValueError("Radius r must be zero or positive.")
    stheta, ctheta = sincos(a)
    if robot == CYL:
        rho, z = r, c
    else:
        if not 0 <= b <= 180:
            raise ValueError("Polar angle φ must be between 0° and 180°.")
        sphi, cphi = sincos(b)
        rho, z = r * sphi, r * cphi
    return rho * ctheta, rho * stheta, z


def reverse(robot, loc):
    x, y, z = checked(robot, loc)
    if robot == CART:
        return x, y, z
    rho = math.hypot(x, y)
    r = rho if robot == CYL else math.hypot(x, y, z)
    if not math.isfinite(r):
        raise ValueError("Radius exceeds numeric range. Rescale the lengths.")
    theta = math.degrees(math.atan2(y, x)) if rho else 0.
    if robot == CYL:
        return theta, rho, z
    phi = math.degrees(math.atan2(rho, z)) if r else 0.
    return theta, phi, r


def angle_note(robot, xyz):
    x, y, z = xyz
    if robot == CART or x or y:
        return ""
    if robot == SPH and z == 0:
        return "At the origin, θ and φ are arbitrary. Both are shown as 0°."
    return "On the Z axis, θ is arbitrary. One valid choice is 0°."


st.set_page_config(page_title="Robot Kinematics", page_icon="🤖", layout="centered")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #FFF0A6 0%, #FFF7D6 48%, #FFE0E9 100%);
    color: #51243A;
}
.block-container {max-width: 900px; padding-top: 2rem; padding-bottom: 3rem;}
h1, h2, h3, p, label, .stMarkdown {color: #51243A;}
.hero {
    background: linear-gradient(110deg, #E83F70, #F45B83);
    padding: 24px 20px; border-radius: 22px; text-align: center;
    color: white; box-shadow: 0 8px 22px #B9476940; margin-bottom: 22px;
}
.hero h1 {color: white; margin: 0; font-size: 2.1rem;}
.hero p {color: #FFF5F7; margin: 7px 0 0 0;}
.section-card {
    background: rgba(255,255,255,.88); border: 2px solid #FFD84D;
    padding: 18px 20px; border-radius: 18px; margin: 12px 0;
}
div[data-testid="stRadio"] > label {font-weight: 700;}
.stButton > button, .stFormSubmitButton > button {
    background: #E83F70; color: white; border: 0; border-radius: 12px;
    font-weight: 700; min-height: 44px;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #C92759; color: white; border: 0;
}
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
    border: 2px solid #31BCE3; border-radius: 10px; background: white;
}
.result-card {
    background: #FFFFFF; border-left: 8px solid #2FA866;
    border-radius: 14px; padding: 16px 20px; margin-top: 16px;
}
.result-title {color: #2FA866; font-weight: 800; font-size: 1.1rem;}
.result-value {color: #51243A; font-size: 1.05rem; line-height: 1.8;}
.hint {background:#DDF6FC; padding:10px 14px; border-radius:12px; color:#24566A;}
div[data-testid="stAlert"] {border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🤖 Robot Kinematics</h1>
  <p>Forward &amp; Inverse Kinematics Calculator</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.subheader("01 · Robot Type")
robot = st.radio(
    "Choose robot",
    options=list(ROBOTS.keys()),
    horizontal=True,
    label_visibility="collapsed",
)
st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.subheader("02 · Kinematics")
kinematics = st.radio(
    "Choose calculation",
    options=["Forward Kinematics", "Inverse Kinematics"],
    horizontal=True,
    label_visibility="collapsed",
)
is_forward = kinematics == "Forward Kinematics"

if robot == CART:
    hint = "Use the same length unit for all axes."
elif robot == CYL:
    hint = "θ from +X toward +Y  •  r ≥ 0  •  Use one length unit"
else:
    hint = "θ from +X toward +Y  •  φ from +Z (0°–180°)  •  r ≥ 0"

st.markdown(f'<div class="hint">{hint}</div>', unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.subheader("03 · " + ("Joint Values" if is_forward else "Hand Position"))
input_names = ROBOTS[robot] if is_forward else XYZ

with st.form("kinematics_form"):
    cols = st.columns(3)
    values = []
    for col, name, index in zip(cols, input_names, range(3)):
        with col:
            values.append(st.number_input(name, value=0.0, format="%.8g", key=f"input_{index}_{robot}_{kinematics}"))
    submitted = st.form_submit_button("Calculate", use_container_width=True)

if st.button("Clear", use_container_width=True):
    for index in range(3):
        st.session_state.pop(f"input_{index}_{robot}_{kinematics}", None)
    st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

if submitted:
    try:
        result = forward(robot, values) if is_forward else reverse(robot, values)
        result_names = XYZ if is_forward else ROBOTS[robot]
        title = "Hand Position (X, Y, Z)" if is_forward else "Joint Values"
        lines = "".join(
            f'<div class="result-value"><b>{name}</b> = {value if value else 0:.10g}</div>'
            for name, value in zip(result_names, result)
        )
        st.markdown(
            f'<div class="result-card"><div class="result-title">{title}</div>{lines}</div>',
            unsafe_allow_html=True,
        )
        if not is_forward:
            note = angle_note(robot, values)
            if note:
                st.info(note)
    except ValueError as error:
        st.error(str(error))

st.caption("Robot Kinematics • Cartesian · Cylindrical · Spherical")