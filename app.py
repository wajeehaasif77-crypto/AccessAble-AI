import streamlit as st
import pandas as pd
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import textwrap
from google import genai
from reportlab.pdfgen import canvas
from urllib.parse import urlparse
from io import BytesIO
# PDF Report Function
def create_pdf_report(
    url,
    images,
    missing_alt,
    h1_headings,
    h2_headings,
    h3_headings,
    inputs,
    missing_labels,
    missing_link_names,
    missing_button_names,
    ai_result
    
):
    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)
    width, height = pdf._pagesize

    y = height - 50

    def add_line(text):
        nonlocal y

        if y < 50:
            pdf.showPage()
            y = height - 50

        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, str(text))
        y -= 18

    pdf.setTitle("AccessAble AI Report")

# Professional PDF Header
    pdf.setFillColorRGB(0.08, 0.25, 0.45)
    pdf.rect(0, height - 105, width, 105, fill=1, stroke=0)

    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, height - 55, "AccessAble AI")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, height - 80, "Website Accessibility Analysis")

    pdf.setFillColorRGB(0, 0, 0)
    y = height - 135

    add_line(f"Website: {url}")
    add_line(
    f"Report Generated: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
    )
    add_line(f"Total Images: {len(images)}")
    add_line(f"Missing ALT Text: {len(missing_alt)}")
    add_line(f"H1 Headings: {len(h1_headings)}")
    add_line(f"H2 Headings: {len(h2_headings)}")
    add_line(f"H3 Headings: {len(h3_headings)}")
    add_line(f"Total Form Fields: {len(inputs)}")
    add_line(f"Missing Form Labels: {len(missing_labels)}")
    add_line(f"Links Missing Names: {len(missing_link_names)}")
    add_line("Details of Links Missing Names:")

    for link in missing_link_names:
     add_line(str(link)[:100])
    add_line(f"Buttons Missing Names: {len(missing_button_names)}")
    add_line("Details of Buttons Missing Names:")

    for button in missing_button_names:
        add_line(str(button)[:100])

    add_line("")
    add_line("Images Missing ALT Text:")

    for img in missing_alt:
        add_line(img.get("src", "Source not available"))

    add_line("")
    add_line("Form Fields Missing Labels:")

    for field in missing_labels:
        add_line(str(field))

    
    add_line("")
    add_line("Form Fields Missing Labels:")

    for field in missing_labels:
        add_line(str(field))

    
    add_line("")
    add_line("AI-POWERED RECOMMENDATIONS")

    for line in ai_result.split("\n"):
        wrapped_lines = textwrap.wrap(line, width=85)

        for wrapped_line in wrapped_lines:
            add_line(wrapped_line)

    add_line("")
    add_line("FINAL REPORT SUMMARY")

    add_line(
        f"Total Images: {len(images)}"
    )

    add_line(
        f"Images Missing ALT: {len(missing_alt)}"
    )

    add_line(
        f"Form Fields Missing Labels: {len(missing_labels)}"
    )

    add_line(
        f"Links Missing Names: {len(missing_link_names)}"
    )

    add_line(
        f"Buttons Missing Names: {len(missing_button_names)}"
    )
    add_line(
        "Note: This is a basic automated accessibility check, "
        "not a complete WCAG audit."
    )

    pdf.save()

    buffer.seek(0)

    return buffer.getvalue()
# Page settings
st.set_page_config(
    page_title="AccessAble AI",
    page_icon="🌐"
)
if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

st.title("🌐 AccessAble AI")
st.subheader("AI-Powered Website Accessibility Checker")

st.markdown("""
Welcome to AccessAble AI!

Scan any public website to identify accessibility issues,
understand problems and get AI-powered solutions.
""")

st.divider()

# URL input
st.subheader("🔍 Website Scanner")

url = st.text_input(
    "Enter Website URL",
    placeholder="https://example.com"
)

st.caption("Enter a public website URL to begin accessibility analysis.")

# Gemini API
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)




# Gemini AI Analysis Function
def analyze_with_ai(missing_alt, missing_labels, h1_headings):

    prompt = f"""
    You are AccessAble AI, an expert website accessibility assistant.

    Analyze these website accessibility findings:

    Total images missing ALT text: {len(missing_alt)}
    Form fields missing labels: {len(missing_labels)}
    H1 headings found: {len(h1_headings)}

    You MUST use all six headings exactly as written below
    Do not skip any heading.
    Do not combine the sections into one paragraph.
    Write a detailed explanation under every heading.

    Use this exact format:

    ## 1. Problem Explanation
    ## 2. Why It Matters
    ## 3. Suggested Solutions
    ## 4. HTML Examples
    ## 5. Priority
    ## 6. Final Recommendation   

    1. Problem Explanation:
    Explain each accessibility issue in simple English.

    2. Why It Matters:
    Explain how these issues affect people using screen readers
    or other assistive technologies.

    3. Suggested Solutions:
    Give practical steps to fix each issue.

    4. HTML Examples:
    Provide simple HTML examples for missing ALT text
    and missing form labels.

    5. Priority:
    Classify the issues as HIGH, MEDIUM or LOW.

    6. Final Recommendation:
    Give a short summary of improvements.

    Important:
    This is an automated basic accessibility check,
    not a complete WCAG accessibility audit.
    Do not claim that untested issues were detected.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# Scan Website Buttons
if st.button("🚀 Scan Website", type="primary", use_container_width=True):

    if not url.strip():

        st.warning("Please enter a website URL.")

    else:

        try:

            # URL validation
            if not url.startswith(("http://", "https://")):
                url = "https://" + url

            parsed_url = urlparse(url)

            if not parsed_url.hostname or "." not in parsed_url.hostname:
                st.error("Please enter a valid public website URL.")
                st.stop()

            # Fetch website
            response = requests.get(
                url,
                timeout=10,
                headers={"User-Agent": "AccessAbleAI/1.0"}
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            st.success("Website scanned successfully!")

            # Image checking
            images = soup.find_all("img")
            links = soup.find_all("a")

            missing_link_names = []

            for link in links:
                 if not link.get_text(strip=True) and not link.find("img") and not link.get("aria-label"):
                       missing_link_names.append(link)

            buttons = soup.find_all("button")

            missing_button_names = []

            for button in buttons:
                if not button.get_text(strip=True) and not button.get("aria-label"):
                    missing_button_names.append(button)

            missing_alt = []

            for img in images:

                alt_text = img.get("alt")

                if alt_text is None or alt_text.strip() == "":
                    missing_alt.append(img)

            # Heading checking
            h1_headings = soup.find_all("h1")
            h2_headings = soup.find_all("h2")
            h3_headings = soup.find_all("h3")

            # Form checking
            inputs = soup.find_all(
                ["input", "textarea", "select"]
            )

            missing_labels = []

            for field in inputs:

                field_id = field.get("id")
                has_label = False

                field_type = field.get("type", "").lower()

                if field_type in ["hidden", "submit", "button", "reset"]:
                    continue

                if field_id:

                    label = soup.find(
                        "label",
                        attrs={"for": field_id}
                    )

                    if label:
                        has_label = True

                if not has_label and field.get("aria-label"):
                    has_label = True

                if not has_label and field.get("aria-labelledby"):
                    has_label = True

                if not has_label:
                    missing_labels.append(field)

            # Website Summary
            st.subheader("Website Scan Summary")

            col1, col2, col3 = st.columns(3)

            col1.metric("🖼️ Total Images", len(images))
            col2.metric("⚠️ Missing ALT", len(missing_alt))
            col3.metric("📝 Form Fields", len(inputs))

            col4, col5, col6 = st.columns(3)

            col4.metric("H1 Headings", len(h1_headings))
            col5.metric("H2 Headings", len(h2_headings))
            col6.metric("Missing Labels", len(missing_labels))
            col7, col8 = st.columns(2)

            col7.metric(
                "Links Missing Names",
                 len(missing_link_names)
            )

            col8.metric(
                "Buttons Missing Names",
                 len(missing_button_names)
            )

            # Issue Severity
            st.subheader("🚨 Accessibility Issues & Priority")

            st.write("Issues are classified according to their priority.") 

            if len(missing_labels) > 0:
                st.error("HIGH: Some form fields are missing labels.")

            if len(missing_alt) > 0:
                st.warning("MEDIUM: Some images are missing ALT text.")

            if len(h1_headings) == 0:
                st.info("LOW: No H1 heading found.")

            # AI Analysis
            st.divider()

            st.subheader("🤖 AI-Powered Accessibility Recommendations")

            st.caption(
            "Gemini AI analyzes detected issues and provides "
            "simple explanations with practical solutions."
)

            try:

                ai_result = analyze_with_ai(
                    missing_alt,
                    missing_labels,
                    h1_headings
                )

                st.write(ai_result)

            except Exception as error:

                 ai_result = "AI recommendations are temporarily unavailable. Please try scanning again later."

                 st.error(f"AI Analysis Error: {error}")

            # Detailed Report
            st.subheader("📋 Detailed Accessibility Report")

            st.write("1. Image Accessibility")
            st.write("Total Images:", len(images))
            st.write("Images Missing ALT:", len(missing_alt))

            st.write("2. Heading Structure")
            st.write("H1:", len(h1_headings))
            st.write("H2:", len(h2_headings))
            st.write("H3:", len(h3_headings))

            st.write("3. Form Accessibility")
            st.write("Total Fields:", len(inputs))
            st.write("Missing Labels:", len(missing_labels))

            # Accessibility Score
            if len(images) > 0:

                score = (
                    (len(images) - len(missing_alt))
                    / len(images)
                ) * 100

            else:

                score = 100
            st.session_state.scan_history.append({
            "Website": url,
            "Images": len(images),
            "Missing ALT": len(missing_alt),
            "Missing Labels": len(missing_labels),
            "Date & Time": datetime.now().strftime("%d-%m-%Y %I:%M %p")
             })
            st.subheader("📊 Website Accessibility Overview")
            st.subheader("📉 Accessibility Issues Chart")

            chart_data = pd.DataFrame({
                "Issue Type": [
                     "Missing ALT",
                     "Missing Labels",
                     "Missing Link Names",
                     "Missing Button Names"
                ],
               "Total Issues": [
                    len(missing_alt),
                    len(missing_labels),
                    len(missing_link_names),
                    len(missing_button_names)
                ]
            })

            st.bar_chart(
              chart_data,
              x="Issue Type",
              y="Total Issues"
            )

            col1, col2 = st.columns(2)

            col1.metric(
           "ALT Practice Score",
            f"{score:.1f}%"
)

            col2.metric(
           "Total Accessibility Issues",
            len(missing_alt) + len(missing_labels) + len(missing_link_names) + len(missing_button_names)
)

            st.progress(score / 100)

            st.caption(
            "The score is based only on image ALT attributes, "
            "not a complete WCAG accessibility audit."
)

            st.caption(
                "This score checks image ALT attributes only. "
            "It is not a complete WCAG accessibility score."
            )

            if len(missing_alt) == 0:

                st.success("No missing ALT text found!")

            else:

                st.warning("Some images are missing ALT text.")

                st.info(
                    "ALT text describes an image for people "
                    "using screen readers."
                )

                # Suggested Solution
                st.subheader("Suggested Solution")

                st.write(
                    "Add a meaningful alt attribute to every "
                    "informative image."
                )

                st.code(
                    '<img src="flower.jpg" alt="A red flower">'
                )

                for number, img in enumerate(missing_alt, start=1):

                    st.write(
                        f"Image {number}: "
                        f"{img.get('src', 'Source not available')}"
                    )

            # PDF Report
            st.divider()

            st.subheader("📄 Download Your Accessibility Report")

            st.write(
            "Download a PDF report containing website scan results, "
            "accessibility issues and detected problems."
)

            pdf_file = create_pdf_report(
                url,
                images,
                missing_alt,
                h1_headings,
                h2_headings,
                h3_headings,
                inputs,
                missing_labels,
                missing_link_names,
                missing_button_names,
                ai_result
            )

            st.download_button(
                 label="Download PDF Report",
                 data=pdf_file,
                 file_name="AccessAbleAI_Report.pdf",
                 mime="application/pdf"
            )

        # Website Scanning Error
        except requests.exceptions.RequestException as error:

            st.error(
                f"Website could not be scanned: {error}"
            )

        except Exception as error:

            st.error(f"Unexpected Error: {error}")



        st.divider()

st.subheader("📜 Scan History")

if st.button("🗑️ Clear Scan History"):
    st.session_state.scan_history = []
    st.success("Scan history cleared successfully!")

if st.session_state.scan_history:
    for number, scan in enumerate(
        st.session_state.scan_history, start=1
    ):
        st.write(f"Scan #{number}")
        st.write(f"Website: {scan['Website']}")
        st.write(f"Total Images: {scan['Images']}")
        st.write(f"Missing ALT: {scan['Missing ALT']}")
        st.write(f"Missing Labels: {scan['Missing Labels']}")
        st.write(f"Date & Time: {scan['Date & Time']}")
        st.divider()
else:
    st.info("No scan history available yet.")


st.subheader("📊 Website Scan Comparison")

if len(st.session_state.scan_history) >= 2:

    previous_scan = st.session_state.scan_history[-2]
    latest_scan = st.session_state.scan_history[-1]

    alt_change = (
        previous_scan["Missing ALT"] - latest_scan["Missing ALT"]
    )

    label_change = (
        previous_scan["Missing Labels"] - latest_scan["Missing Labels"]
    )

    st.subheader("📈 Comparison Summary")

    if alt_change > 0:
        st.success(f"Missing ALT improved by {alt_change} issues.")
    elif alt_change < 0:
        st.warning(f"Missing ALT increased by {abs(alt_change)} issues.")
    else:
        st.info("Missing ALT: No Change.")

    if label_change > 0:
        st.success(f"Missing Labels improved by {label_change} issues.")
    elif label_change < 0:
        st.warning(f"Missing Labels increased by {abs(label_change)} issues.")
    else:
        st.info("Missing Labels: No Change.")
    st.write("### Previous Scan")
    st.write(f"Website: {previous_scan['Website']}")
    st.write(f"Missing ALT: {previous_scan['Missing ALT']}")
    st.write(f"Missing Labels: {previous_scan['Missing Labels']}")

    st.write("### Latest Scan")
    st.write(f"Website: {latest_scan['Website']}")
    st.write(f"Missing ALT: {latest_scan['Missing ALT']}")
    st.write(f"Missing Labels: {latest_scan['Missing Labels']}")

else:
    st.info("Please scan at least two websites to compare results.")