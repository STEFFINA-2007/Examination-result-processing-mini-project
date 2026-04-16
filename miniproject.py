import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Page Configuration
st.set_page_config(page_title="Student Result Analytics", layout="wide")

# Subject-Credit Mapping
CREDITS = {
    "Math": 4, "Physics": 3, "Programming": 3, "Mechanics": 3,
    "Graphics": 2, "English": 2, "Workshop": 2
}

def get_grade(mark):
    if mark >= 90: return "O", 10
    elif mark >= 80: return "A+", 9
    elif mark >= 70: return "A", 8
    elif mark >= 60: return "B+", 7
    elif mark >= 50: return "B", 6
    else: return "F", 0

# --- UI Header ---
st.title(" Student Performance Management System")
st.markdown("Enter student details below to generate comprehensive reports and analytics.")

# --- Sidebar for Data Input ---
with st.sidebar:
    st.header("Student Entry")
    num_students = st.number_input("Number of Students", min_value=1, max_value=50, value=1)
    
    all_student_data = []
    
    for i in range(num_students):
        with st.expander(f"👤 Student {i+1} Details", expanded=(i==0)):
            # Setting value=None removes the default 0
            roll = st.number_input(f"Roll No", key=f"roll_{i}", step=1, value=None)
            name = st.text_input(f"Name", key=f"name_{i}")
            
            st.markdown("---")
            st.caption(" **Max Marks: Internal (40) | End Sem (100)**")
            
            student_entry = {"Roll": roll, "Name": name}
            total_points = 0
            grand_total_marks = 0
            
            for sub, credit in CREDITS.items():
                st.write(f"**{sub}**")
                col1, col2 = st.columns(2)
                with col1:
                    # value=None makes the box empty until you type
                    internal = st.number_input(f"Internal (Max 40)", 0.0, 40.0, key=f"{sub}_int_{i}", value=None)
                with col2:
                    end_sem = st.number_input(f"End Sem (Max 100)", 0.0, 100.0, key=f"{sub}_end_{i}", value=None)
                
                # Default to 0 for calculation if user hasn't typed yet
                val_int = internal if internal is not None else 0.0
                val_end = end_sem if end_sem is not None else 0.0
                
                total = val_int + (val_end * 0.6)
                grade, point = get_grade(total)
                
                total_points += (point * credit)
                grand_total_marks += total
                student_entry[sub] = round(total, 2)
                student_entry[f"{sub}_G"] = grade
                
            student_entry["GPA"] = round(total_points / sum(CREDITS.values()), 2)
            student_entry["Percentage"] = round((grand_total_marks / (len(CREDITS) * 100)) * 100, 2)
            all_student_data.append(student_entry)

# --- Main Logic ---
if st.button(" Generate Result Sheet & Analytics"):
    if not all_student_data or all_student_data[0]['Roll'] is None:
        st.error("Please enter student details first!")
    else:
        df = pd.DataFrame(all_student_data)
        subjects = list(CREDITS.keys())

        # 1. Comprehensive Result Sheet
        st.subheader("Comprehensive Result Sheet")
        display_columns = ["Roll", "Name"]
        for sub in subjects:
            display_columns.extend([sub, f"{sub}_G"])
        display_columns.extend(["GPA", "Percentage"])
        
        st.dataframe(df[display_columns], use_container_width=True)

        # 2. Key Metrics
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.subheader(" Toppers (GPA >= 8.5)")
            toppers = df[df["GPA"] >= 8.5].sort_values(by="GPA", ascending=False)
            st.table(toppers[["Roll", "Name", "GPA"]])

        with col_b:
            st.subheader("Failures")
            fail_cols = [f"{s}_G" for s in subjects]
            fail_mask = df[fail_cols].eq("F").any(axis=1)
            failures = df[fail_mask]
            if not failures.empty:
                st.table(failures[["Roll", "Name", "GPA"]])
            else:
                st.success("No failures recorded!")

        # 3. Visualizations
        st.divider()
        st.subheader("📈 Performance Analytics")
        
        fig_col1, fig_col2 = st.columns(2)
        
        with fig_col1:
            st.markdown("**Subject Averages**")
            sub_avg = df[subjects].mean()
            fig1, ax1 = plt.subplots()
            sub_avg.plot(kind='bar', color='skyblue', edgecolor='black', ax=ax1)
            plt.xticks(rotation=45)
            st.pyplot(fig1)

        with fig_col2:
            st.markdown("**GPA Distribution**")
            fig2, ax2 = plt.subplots()
            sns.histplot(df["GPA"], kde=True, color="purple", ax=ax2)
            st.pyplot(fig2)

        # Pie Chart
        st.markdown("<center><b>Class Composition</b></center>", unsafe_allow_html=True)
        fail_count = len(df[fail_mask])
        topper_count = len(toppers)
        avg_count = len(df) - topper_count - fail_count

        fig3, ax3 = plt.subplots(figsize=(5, 5))
        ax3.pie([topper_count, avg_count, fail_count], 
                labels=["Toppers", "Average", "Failures"], 
                autopct='%1.1f%%', colors=["#FFD700", "#ADFF2F", "#FF6347"])
        st.pyplot(fig3)
