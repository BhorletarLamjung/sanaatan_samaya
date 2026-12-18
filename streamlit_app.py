import re
from base64 import b64encode
from fractions import Fraction
from pathlib import Path

import streamlit as st


# Each unit is (duration, measured_in_years).
# If measured_in_years is False, the duration is in seconds.
GROUPS = {
    "Modern time": {
        "सेकेण्ड": (1, False),
        "मिनेट": (60, False),
        "घण्टा": (3600, False),
        "दिन": (86_400, False),
        "हप्ता": (604_800, False),
        "वर्ष": (1, True),
    },
    "Traditional everyday time": {
        "बिपल": (Fraction(2, 5), False),
        "पल": (24, False),
        "घडी": (1440, False),
        "प्रहर": (10_800, False),
    },
    "Yugas and cosmic cycles": {
        "सत्य यूग": (1_728_000, True),
        "त्रेता यूग": (1_296_000, True),
        "द्वापर यूग": (864_000, True),
        "कली यूग": (432_000, True),
        "महायूग": (4_320_000, True),
        "मनवन्तर": (306_720_000, True),
        "कल्प": (4_320_000_000, True),
        "ब्रह्माको एक दिन": (8_640_000_000, True),
        "ब्रह्माको एक बर्ष": (3_110_400_000_000, True),
        "ब्रह्माको एक जीवन": (311_040_000_000_000, True),
    },
}

UNITS = {unit: factor for group in GROUPS.values() for unit, factor in group.items()}

YEAR_SECONDS = {
    "Julian बर्ष · 365.25 days": 31_557_600,
    "Gregorian बर्ष · 365.2425 days": 31_556_952,
    "Fixed बर्ष · 365 days": 31_536_000,
}

EXAMPLES = {
    "पल to सेकेण्ड": ("पल", "सेकेण्ड"),
    "घडी to मिनेट": ("घडी", "मिनेट"),
    "दिन to प्रहर": ("दिन", "प्रहर"),
    "कल्प to बर्ष": ("कल्प", "बर्ष"),
    "ब्रह्माको एक जीवन to सेकेण्ड": ("ब्रह्माको एक जीवन", "सेकेण्ड"),
}

def add_brahma_background():
    app_folder = Path(__file__).resolve().parent
    image_paths = (
        app_folder / "static" / "brahma-background.png",
        app_folder / "brahma-background.png",
    )
    image_path = next((path for path in image_paths if path.is_file()), None)

    if image_path is None:
        st.warning(
            "Background image missing. Add static/brahma-background.png "
            "or put brahma-background.png beside streamlit_app.py."
        )
        return

    image_data = b64encode(image_path.read_bytes()).decode("ascii")
    st.markdown(
        f"""
        <style>
        .stApp,
        [data-testid="stAppViewContainer"] {{
            background-color: #101225;
        }}

        [data-testid="stAppViewContainer"] {{
            background-image:
                linear-gradient(
                    90deg,
                    rgba(16, 18, 37, 0.88),
                    rgba(16, 18, 37, 0.22)
                ),
                url("data:image/png;base64,{image_data}");
            background-position: right center;
            background-size: cover;
            background-repeat: no-repeat;
        }}

        [data-testid="stHeader"],
        [data-testid="stMain"] {{
            background: transparent;
        }}

        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stMarkdownContainer"] > p,
        [data-testid="stCaptionContainer"] p,
        [data-testid="stWidgetLabel"] p {{
            color: #fff4df;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def parse_amount(text):
    text = text.strip()
    match = re.fullmatch(
        r"\+?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?",
        text,
    )
    if not match or abs(int(match[1] or 0)) > 100:
        raise ValueError("Enter a nonnegative number. Use exponents from −100 to 100.")
    return Fraction(text)


def seconds_per_unit(unit, seconds_per_year):
    size, year_based = UNITS[unit]
    return Fraction(size) * (seconds_per_year if year_based else 1)


def format_duration(value, places):
    scale = 10 ** places
    scaled = value * scale
    rounded = int(scaled + Fraction(1, 2))

    if value and rounded == 0:
        exponent = 0
        while value < 1:
            value *= 10
            exponent -= 1
        return f"{format_duration(value, places)}e{exponent}"

    whole, remainder = divmod(rounded, scale)
    decimal = f"{remainder:0{places}d}".rstrip("0")
    prefix = "≈ " if scaled != rounded else ""
    return f"{prefix}{whole:,}" + (f".{decimal}" if decimal else "")


def swap_units():
    st.session_state.source, st.session_state.target = (
        st.session_state.target,
        st.session_state.source,
    )


def load_example(label):
    st.session_state.source, st.session_state.target = EXAMPLES[label]
    st.session_state.amount = "1"


def main():
    st.set_page_config(page_title="काल चक्र | वैदिक समय रुपान्तरक")
    add_brahma_background()

    st.caption("कालचक्र")
    st.title("काल चक्र")
    st.write(
        "वैदिक समय अनि आधुनिक समय"
    )

    # Reset saved selections if they refer to an older unit name.
    if st.session_state.get("source") not in UNITS:
        st.session_state.source = "Pala"
    if st.session_state.get("target") not in UNITS:
        st.session_state.target = "सेकेण्ड"
    st.session_state.setdefault("amount", "1")

    with st.container(border=True):
        st.subheader("समय रुपान्तरण")
        raw_amount = st.text_input(
            "Amount",
            max_chars=180,
            key="amount",
            help="Decimals and scientific notation such as 1e6 are supported.",
        )

        left, right = st.columns(2)
        source = left.selectbox("From", list(UNITS), key="source")
        target = right.selectbox("To", list(UNITS), key="target")
        st.button("यहाँ बाट समय-एकाइ बदल्न सकिनेछ", on_click=swap_units)
        )
with st.expander("Conversion settings"):
            year = st.selectbox("Days per year", list(YEAR_SECONDS))
            places = st.selectbox(
                "Maximum decimal places", [6, 12, 20, 30], index=1
            )

        try:
            amount = parse_amount(raw_amount)
        except ValueError as error:
            st.info(str(error))
        else:
            seconds_per_year = YEAR_SECONDS[year]
            ratio = seconds_per_unit(source, seconds_per_year) / seconds_per_unit(
                target, seconds_per_year
            )
            result = f"{format_duration(amount * ratio, places)} {target}"
            st.code(result, language=None)
            st.caption(
                f"Per unit · {source} → {format_duration(ratio, places)} {target}"
            )

    with st.expander("Example conversions"):
        for label in EXAMPLES:
            st.button(label, on_click=load_example, args=(label,))

    with st.expander("Conversion settings"):
            year = st.selectbox("Days per year", list(YEAR_SECONDS))
            places = st.selectbox(
                "Maximum decimal places", [6, 12, 20, 30], index=1

    with st.expander("Unit reference"):
        for heading, units in GROUPS.items():
            st.markdown(f"**{heading}**")
            rows = [
                f"| {name} | {format_duration(Fraction(size), 6)} "
                f"{'years' if year_based else 'seconds'} |"
                for name, (size, year_based) in units.items()
                if name != "Years"
            ]
            st.markdown("\n".join(["| Unit | Duration |", "|---|---|", *rows]))

        st.write(
            "The four yuga durations include their dawn and dusk periods. "
            "A manvantara spans 71 mahāyugas, excluding its transition interval. "
            "A kalpa includes 14 manvantaras and 15 transition intervals."
        )
        st.write(
            "The year setting applies to conversions between year-based units "
            "and shorter units. Each day is fixed at 24 hours. "
            "The ≈ sign marks rounded values."
        )


if __name__ == "__main__":
    main()
