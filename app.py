from datetime import datetime, date as date_class, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from utils.workout_reminders import generate_workout_reminder
from utils.weekly_challenges import generate_weekly_challenges
from utils.milestone_tracker import calculate_fitness_milestones
from utils.fitness_monitor import monitor_fitness_consistency
from utils.workout_adapter import adapt_workout_plan
from utils.schedule_recommender import recommend_workout_schedule
from utils.habit_analyzer import analyze_fitness_habits
from utils.goal_recommender import recommend_weekly_goals
from utils.predictor import predict_exercise
from utils.database import (
    init_db, create_user, login_user, save_workout, get_workouts,
    save_fitness_profile, get_fitness_profile
)
from utils.analytics import calculate_fitness_analytics
from utils.planner import generate_weekly_plan
from utils.goals import calculate_goal_progress
from utils.reports import generate_fitness_report
from utils.recommender import generate_history_recommendations
from utils.streak import calculate_workout_streak
from utils.performance import evaluate_workout_performance


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Fitness AI Coach",
    page_icon="🏋️",
    layout="wide"
)

init_db()

# ---------------- SESSION STATE ----------------

for key, default in {
    "logged_in": False,
    "username": "",
    "name": ""
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ---------------- LOGIN / SIGNUP ----------------

if not st.session_state.logged_in:
    st.title("🏋️ Smart Fitness AI Coach")
    st.write("AI-powered fitness coaching assistant")

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])

    with tab1:
        st.subheader("Login")
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            name = login_user(username, password)
            if name:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.name = name
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab2:
        st.subheader("Create Account")
        name = st.text_input("Full Name", key="signup_name")
        username = st.text_input("Choose Username", key="signup_user")
        password = st.text_input("Create Password", type="password", key="signup_pass")
        confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")

        if st.button("Sign Up"):
            if not name or not username or not password:
                st.warning("Please fill all fields.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif len(password) < 6:
                st.warning("Password must contain at least 6 characters.")
            elif create_user(name, username, password):
                st.success("Account created successfully! Please login.")
            else:
                st.error("Username already exists.")

    st.stop()


# ---------------- SHARED LOGGED-IN DATA ----------------

username = st.session_state.username
history = get_workouts(username)
profile = get_fitness_profile(username)

# ---------------- SIDEBAR ----------------

st.sidebar.success(f"Welcome, {st.session_state.name}")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.name = ""
    for key in [
        "last_workout", "weekly_plan", "plan_goal", "plan_level",
        "smart_schedule", "workout_adaptation", "workout_reminder"
    ]:
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.header("⚙️ User Settings")
weight = st.sidebar.number_input(
    "Weight (kg)", min_value=30, max_value=200, value=70
)
duration = st.sidebar.number_input(
    "Workout duration (minutes)", min_value=1, max_value=300, value=30
)

st.sidebar.divider()
st.sidebar.header("🧭 Navigation")

selected_page = st.sidebar.radio(
    "Choose a section:",
    [
        "🏠 Dashboard",
        "🏋️ Workout Prediction",
        "📅 Workout Planning",
        "🎯 Goals & Challenges",
        "🧠 AI Fitness Intelligence",
        "📊 Analytics & Reports",
        "📋 Workout History",
        "👤 My Profile"
    ],
    key="main_navigation"
)


# ============================== DASHBOARD ==============================

if selected_page == "🏠 Dashboard":
    st.title("🏠 Fitness Dashboard")
    st.write(
        f"Welcome back, **{st.session_state.name}**! "
        "Here is a snapshot of your fitness activity."
    )

    total_workouts = len(history)
    total_calories = sum(float(row[5] or 0) for row in history)
    total_duration = sum(float(row[3] or 0) for row in history)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Workouts", total_workouts)
    c2.metric("Estimated Calories Burned", f"{total_calories:.0f} kcal")
    c3.metric("Total Exercise Duration", f"{total_duration:.0f} min")

    st.divider()
    st.subheader("👤 Your Fitness Settings")
    c1, c2, c3 = st.columns(3)
    c1.metric("Fitness Goal", profile["fitness_goal"])
    c2.metric("Experience Level", profile["fitness_level"])
    c3.metric("Preferred Duration", f'{profile["preferred_duration"]} min')

    if history:
        st.subheader("🕒 Recent Workouts")
        recent = history[:5]
        recent_df = pd.DataFrame(
            recent,
            columns=[
                "Date", "Workout", "Category",
                "Duration (minutes)", "Weight (kg)", "Calories Burned"
            ]
        )
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info("You have not saved any workouts yet. Visit Workout Prediction to record your first workout.")

    st.info("Use the navigation menu on the left to explore your fitness tools.")


# ============================== WORKOUT PREDICTION ==============================

elif selected_page == "🏋️ Workout Prediction":
    st.title("🏋️ Smart Fitness AI Coach")
    st.write("Welcome to your AI-powered fitness coaching assistant.")
    st.info(
        "Enter a workout description and the AI will "
        "identify the corresponding exercise category."
    )
    st.subheader("🔍 Exercise / Workout Prediction")

    user_input = st.text_input(
        "Enter your workout description:",
        placeholder="Example: running for 30 minutes"
    )

    if st.button("Predict Exercise"):
        if not user_input.strip():
            st.warning("Please enter a workout description.")
        else:
            try:
                exercise, method = predict_exercise(user_input)
                text_input_lower = user_input.lower()

                yoga_keywords = [
                    "yoga", "yoga pose", "yoga poses", "surya namaskar",
                    "sun salutation", "hatha yoga", "vinyasa yoga",
                    "ashtanga yoga", "power yoga", "yoga session",
                    "yoga practice", "yoga breathing", "pranayama",
                    "meditation"
                ]

                if any(keyword in text_input_lower for keyword in yoga_keywords):
                    exercise = "Yoga"
                    method = "Yoga Keyword Detection"

                if any(x in text_input_lower for x in ["walking", "walk", "slow walk"]):
                    met = 3.5
                elif any(x in text_input_lower for x in ["running", "run", "jogging", "jog"]):
                    met = 8.0
                elif any(x in text_input_lower for x in ["cycling", "bike", "biking"]):
                    met = 7.5
                elif any(x in text_input_lower for x in ["swimming", "swim"]):
                    met = 6.0
                elif exercise in ["Strength", "Powerlifting", "Olympic Weightlifting"]:
                    met = 6.0
                elif exercise == "Plyometrics":
                    met = 8.0
                elif exercise in ["Stretching", "Yoga"]:
                    met = 3.0
                elif exercise == "Strongman":
                    met = 7.0
                else:
                    met = 5.0

                calories = met * 3.5 * weight / 200 * duration
                st.session_state.last_workout = {
                    "workout": user_input,
                    "category": exercise,
                    "method": method,
                    "duration": duration,
                    "weight": weight,
                    "calories": calories
                }
            except Exception as e:
                st.error(f"Prediction error: {e}")

    if "last_workout" in st.session_state:
        w = st.session_state.last_workout
        st.success(f"🏋️ Predicted Exercise/Activity: **{w['category']}**")
        st.info(f"🔎 Detection: **{w['method']}**")
        st.metric("🔥 Calories Burned", f"{w['calories']:.0f} Calories")

        recommendations = {
            "Cardio": [
                "Keep a steady pace.", "Stay hydrated.",
                "Include 5–10 minutes of cooldown."
            ],
            "Strength": [
                "Focus on proper form.", "Rest between sets.",
                "Increase weight gradually."
            ],
            "Powerlifting": [
                "Warm up thoroughly.", "Prioritize technique.",
                "Allow adequate recovery."
            ],
            "Olympic Weightlifting": [
                "Practice technique with manageable weight.",
                "Warm up shoulders and hips.",
                "Avoid sacrificing form for weight."
            ],
            "Plyometrics": [
                "Use proper landing technique.",
                "Keep repetitions controlled.",
                "Rest between explosive sets."
            ],
            "Stretching": [
                "Hold stretches comfortably.", "Avoid bouncing.",
                "Breathe normally."
            ],
            "Yoga": [
                "Focus on controlled breathing throughout your session.",
                "Practice poses according to your flexibility level.",
                "Maintain proper alignment and avoid forcing difficult poses.",
                "Stay hydrated and relax between poses."
            ],
            "Strongman": [
                "Use controlled movements.", "Protect your lower back.",
                "Take sufficient rest."
            ]
        }

        st.subheader("💡 AI Workout Recommendations")
        for item in recommendations.get(w["category"], []):
            st.write("•", item)

        st.divider()
        if st.button("💾 Save Workout"):
            save_workout(
                username,
                w["workout"],
                w["category"],
                w["duration"],
                w["weight"],
                w["calories"],
                datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M")
            )
            st.success("✅ Workout saved to your history!")
            st.rerun()


# ============================== WORKOUT PLANNING ==============================

elif selected_page == "📅 Workout Planning":
    st.title("🗓️ Personalized Weekly Workout Planner")
    st.write(
        "Generate a weekly workout schedule based on your "
        "saved fitness preferences, experience and available time."
    )

    goal_options = [
        "Weight Loss", "Muscle Gain", "General Fitness",
        "Flexibility", "Improve Endurance"
    ]
    level_options = ["Beginner", "Intermediate", "Advanced"]

    saved_goal = profile["fitness_goal"]
    saved_level = profile["fitness_level"]
    saved_duration = profile["preferred_duration"]
    saved_weight = profile.get("body_weight")

    goal_index = goal_options.index(saved_goal) if saved_goal in goal_options else 2
    level_index = level_options.index(saved_level) if saved_level in level_options else 0

    with st.container(border=True):
        st.subheader("🎯 Customize Your Fitness Plan")
        goal = st.selectbox(
            "Select your fitness goal:", goal_options,
            index=goal_index, key=f"planner_goal_{username}"
        )
        fitness_level = st.selectbox(
            "Select your fitness level:", level_options,
            index=level_index, key=f"planner_level_{username}"
        )
        available_days = st.slider(
            "How many days per week can you exercise?",
            min_value=1, max_value=7, value=5,
            key=f"planner_days_{username}"
        )
        workout_duration = st.slider(
            "Preferred workout duration (minutes):",
            min_value=10, max_value=120,
            value=max(10, min(120, int(saved_duration))),
            step=5, key=f"planner_duration_{username}"
        )

        if st.button("✨ Generate My Weekly Plan"):
            try:
                weekly_plan = generate_weekly_plan(
    goal,
    fitness_level,
    workout_duration,
    available_days,
    profile.get("body_weight")
)
                
                st.session_state.weekly_plan = weekly_plan
                st.session_state.plan_goal = goal
                st.session_state.plan_level = fitness_level
                st.success("Your personalized weekly plan is ready!")
            except Exception as e:
                st.error(f"Unable to generate workout plan: {e}")

    if "weekly_plan" in st.session_state:
        st.subheader("📅 Your Weekly Fitness Schedule")
        st.write(f"**Fitness Goal:** {st.session_state.get('plan_goal', '')}")
        st.write(f"**Fitness Level:** {st.session_state.get('plan_level', '')}")
        for day in st.session_state.weekly_plan:
            with st.container(border=True):
                st.subheader(day["day"])
                st.write(f"**Category:** {day['category']}")
                st.write(f"**Activity:** {day['activity']}")
                                if day["duration"] > 0:
                    st.write(f"**Duration:** {day['duration']} minutes")

                    if day.get("estimated_calories") is not None:
                        st.write(
                            f"🔥 **Estimated Calories Burned:** "
                            f"{day['estimated_calories']} kcal"
                        )
                else:
                    st.info("Recovery day")
           

    st.divider()
    st.header("📅 Intelligent Workout Scheduling Recommendations")
    st.write(
        "Discover a suitable weekly workout schedule based on "
        "your workout history, fitness goal and experience level."
    )

    schedule_days = st.slider(
        "Choose your preferred workout days per week",
        min_value=1, max_value=7, value=5,
        key=f"smart_schedule_days_{username}"
    )

    if st.button("🤖 Generate Intelligent Workout Schedule"):
        try:
            schedule_data = recommend_workout_schedule(
                history, profile["fitness_goal"],
                profile["fitness_level"], schedule_days
            )
            st.session_state.smart_schedule = schedule_data
            st.success("Your intelligent workout schedule is ready!")
        except Exception as e:
            st.error(f"Unable to generate schedule: {e}")

    if "smart_schedule" in st.session_state:
        schedule_data = st.session_state.smart_schedule
        st.subheader("🏋️ Your Recommended Weekly Schedule")
        st.write(f"**Fitness Goal:** {profile['fitness_goal']}")
        st.write(f"**Experience Level:** {profile['fitness_level']}")

        c1, c2 = st.columns(2)
        c1.metric("Workout Days", len(schedule_data["recommended_workout_days"]))
        c2.metric("Rest Days", len(schedule_data["recommended_rest_days"]))

        for day in schedule_data["schedule"]:
            with st.container(border=True):
                st.subheader(day["day"])
                if day["status"] == "Workout Day":
                    st.success("🏋️ Workout Day")
                    st.write(f"**Recommended Activity:** {day['activity']}")
                    st.write(f"**Suggested Duration:** {day['duration']} minutes")
                    st.caption(
                        f"Historical workouts on this day: {day['historical_workouts']}"
                    )
                else:
                    st.info("🌿 Recovery / Rest Day")
                    st.write(day["activity"])

        st.caption(
            "This schedule is a rule-based recommendation using historical "
            "activity patterns and saved preferences. Adjust it according "
            "to your recovery and availability."
        )


# ============================== GOALS & CHALLENGES ==============================

elif selected_page == "🎯 Goals & Challenges":
    st.title("🎯 Goals & Challenges")

    st.header("🏆 Personalized Fitness Milestone Tracker")
    st.write(
        "Track your fitness achievements and discover "
        "the next targets in your fitness journey."
    )

    milestone_data = calculate_fitness_milestones(history)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Workouts", milestone_data["total_workouts"])
    c2.metric("Total Calories Burned", f'{milestone_data["total_calories"]:.1f}')
    c3.metric("Total Exercise Duration", f'{milestone_data["total_duration"]:.0f} min')

    st.subheader("🎯 Milestone Progress")
    for milestone in milestone_data["milestones"]:
        with st.container(border=True):
            st.write(f'**{milestone["category"]}**')
            value = milestone["value"]
            data = milestone["data"]
            target = data["next_target"]
            if target is not None:
                st.progress(min(value / target, 1.0))
                st.write(f'Current: {value} {data["unit"]}')
                st.write(f'Next milestone: {target} {data["unit"]}')
                st.caption(
                    f'{data["remaining"]:.1f} {data["unit"]} '
                    "remaining to reach your next milestone."
                )
            else:
                st.success("🎉 All currently defined milestones completed!")
            if data["completed"]:
                st.write(
                    f'**Completed milestones:** '
                    f'{", ".join(map(str, data["completed"]))}'
                )
            else:
                st.caption("Your first milestone is waiting!")

    st.divider()
    st.header("🏅 Personalized Weekly Fitness Challenges")
    challenge_data = generate_weekly_challenges(
        history, profile["fitness_goal"], profile["fitness_level"]
    )
    st.subheader("🎯 Your Weekly Challenges")

    for challenge in challenge_data["challenges"]:
        with st.container(border=True):
            st.write(f'**{challenge["name"]}**')
            st.progress(challenge["progress"])
            c1, c2 = st.columns(2)
            c1.metric("Current Progress", f'{challenge["current"]} {challenge["unit"]}')
            c2.metric("Weekly Target", f'{challenge["target"]} {challenge["unit"]}')
            if challenge["completed"]:
                st.success("🎉 Challenge completed!")
            else:
                st.info(
                    f'{challenge["remaining"]:.1f} '
                    f'{challenge["unit"]} remaining to complete!'
                )

    completed_count = sum(
        challenge["completed"] for challenge in challenge_data["challenges"]
    )
    st.metric("Challenges Completed", f"{completed_count}/3")
    if completed_count == 3:
        st.balloons()
        st.success("🏆 Amazing! You completed all your weekly challenges!")

    st.caption(
        "Weekly progress is calculated from saved workout history. "
        "Challenge targets are rule-based suggestions."
    )

    st.divider()
    st.title("🎯 Weekly Fitness Goal Tracker")
    st.write(
        "Set weekly fitness targets and monitor your progress "
        "using your saved workout records."
    )

    recommended_goals = recommend_weekly_goals(
        history,
        profile["fitness_goal"],
        profile["fitness_level"],
        profile["preferred_duration"]
    )

    st.subheader("🤖 Intelligent Weekly Goal Recommendations")
    st.write(
        "These suggested targets are calculated using your recent "
        "28-day workout history and saved fitness preferences."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Recommended Workouts", f"{recommended_goals['workouts_target']} per week")
    c2.metric("Recommended Calories", f"{recommended_goals['calories_target']} kcal")
    c3.metric("Recommended Duration", f"{recommended_goals['duration_target']} min")
    st.info(recommended_goals["goal_tip"])
    st.caption(
        "These are approximate activity targets, not medical or "
        "guaranteed calorie-burn recommendations."
    )

    st.subheader("Set Your Weekly Targets")
    c1, c2, c3 = st.columns(3)
    with c1:
        target_workouts = st.number_input(
            "Target workouts per week", min_value=1, max_value=21, value=5
        )
    with c2:
        target_calories = st.number_input(
            "Target calories per week", min_value=100, max_value=20000, value=1500
        )
    with c3:
        target_duration = st.number_input(
            "Target workout minutes per week", min_value=30, max_value=3000, value=150
        )

    today = date_class.today()
    week_start = today - timedelta(days=today.weekday())
    weekly_history = []
    for row in history:
        try:
            workout_date = date_class.fromisoformat(str(row[0])[:10])
            if week_start <= workout_date <= today:
                weekly_history.append(row)
        except (ValueError, TypeError):
            continue

    actual_workouts = len(weekly_history)
    actual_calories = sum(float(row[5] or 0) for row in weekly_history)
    actual_duration = sum(float(row[3] or 0) for row in weekly_history)

    progress = calculate_goal_progress(
        target_workouts, target_calories, target_duration,
        actual_workouts, actual_calories, actual_duration
    )

    st.divider()
    st.subheader("📊 Your Weekly Progress")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Workouts Completed", f"{actual_workouts} / {target_workouts}")
        st.progress(progress["workout_progress"] / 100)
        st.caption(f'{progress["workout_progress"]}% completed')
    with c2:
        st.metric("Calories Burned", f"{actual_calories:.0f} / {target_calories}")
        st.progress(progress["calorie_progress"] / 100)
        st.caption(f'{progress["calorie_progress"]}% completed')
    with c3:
        st.metric("Workout Duration", f"{actual_duration:.0f} / {target_duration} min")
        st.progress(progress["duration_progress"] / 100)
        st.caption(f'{progress["duration_progress"]}% completed')

    st.subheader("🏆 Overall Goal Achievement")
    overall = progress["overall_progress"]
    st.progress(overall / 100)
    st.metric("Overall Weekly Goal Completion", f"{overall}%")
    if overall >= 100:
        st.success("🎉 Congratulations! You achieved all your weekly targets!")
    elif overall >= 75:
        st.success("Excellent progress! You are close to completing your goals.")
    elif overall >= 40:
        st.info("Good progress! Keep working towards your weekly targets.")
    else:
        st.info("Your fitness journey is underway. Keep building consistency!")


# ============================== AI FITNESS INTELLIGENCE ==============================

elif selected_page == "🧠 AI Fitness Intelligence":
    st.title("🧠 AI Fitness Intelligence")

    st.header("⚙️ Smart Workout Adaptation Engine")
    st.write(
        "Get dynamically adjusted workout recommendations based on "
        "your recent workout activity and fitness profile."
    )

    if st.button("🤖 Adapt My Workout Plan"):
        try:
            adaptation = adapt_workout_plan(
                history,
                profile["fitness_goal"],
                profile["fitness_level"],
                profile["preferred_duration"]
            )
            st.session_state.workout_adaptation = adaptation
            st.success("Your workout plan has been adapted!")
        except Exception as e:
            st.error(f"Unable to adapt workout plan: {e}")

    if "workout_adaptation" in st.session_state:
        adaptation = st.session_state.workout_adaptation
        st.subheader("📊 Your Workout Adaptation Results")
        c1, c2, c3 = st.columns(3)
        c1.metric("Adjustment", adaptation["adjustment"])
        c2.metric("Intensity", adaptation["intensity"])
        c3.metric("Suggested Duration", f'{adaptation["recommended_duration"]} min')
        st.write(f'**Recent Workouts:** {adaptation["recent_workouts"]}')
        st.write(f'**Active Days:** {adaptation["active_days"]}')
        st.info(adaptation["reason"])
        st.write(f'**Weekly Progress:** {adaptation["progress_note"]}')
        st.success(f'**Recovery Recommendation:** {adaptation["recovery_tip"]}')
        st.caption(
            "Recommendations are rule-based and use recorded workout activity. "
            "They are not medical advice. Adjust exercise according to your "
            "comfort and recovery."
        )

    st.divider()
    st.header("🛡️ Intelligent Fitness Risk & Consistency Monitoring")
    st.write(
        "Monitor your workout consistency, identify changes in activity "
        "patterns and receive recommendations for maintaining a balanced routine."
    )

    monitoring_data = monitor_fitness_consistency(history)
    st.subheader("📊 Fitness Monitoring Overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Activity Status", monitoring_data["consistency_status"])
    c2.metric("Activity Level", monitoring_data["risk_level"])
    c3.metric("Recent Workouts", monitoring_data["recent_workouts"])
    c4, c5 = st.columns(2)
    c4.metric("Active Days (Last 7 Days)", monitoring_data["active_days"])
    c5.metric("Activity Trend", monitoring_data["trend"])

    if monitoring_data["days_since_last_workout"] is not None:
        st.write(
            f'**Days since last workout:** '
            f'{monitoring_data["days_since_last_workout"]}'
        )
    else:
        st.write("**Days since last workout:** No workout recorded")

    st.info(monitoring_data["alert"])
    st.success(f'**Recommendation:** {monitoring_data["recommendation"]}')
    st.caption(
        "This is a rule-based activity monitoring feature, not a medical "
        "assessment or a diagnosis of overtraining."
    )

    st.divider()
    st.header("🧠 AI-Based Fitness Habit Analysis")
    st.write(
        "Understand your workout habits, identify activity patterns "
        "and discover ways to improve fitness consistency."
    )

    habit_data = analyze_fitness_habits(history)
    c1, c2, c3 = st.columns(3)
    c1.metric("Active Workout Days", f"{habit_data['active_days']} / 28")
    c2.metric("Workout Consistency", f"{habit_data['consistency']}%")
    c3.metric("Habit Level", habit_data["habit_level"])
    st.progress(habit_data["consistency"] / 100)

    st.subheader("📅 Your Workout Patterns")
    c1, c2 = st.columns(2)
    c1.metric("Most Active Day", habit_data["most_active_day"])
    c2.metric("Least Active Day", habit_data["least_active_day"])
    st.write(f"🏋️ **Favorite Workout Category:** {habit_data['favorite_category']}")
    st.write(f"⏱️ **Average Workout Duration:** {habit_data['average_duration']} minutes")

    st.subheader("🔍 Fitness Habit Insights")
    for insight in habit_data["insights"]:
        st.info(insight)

    st.subheader("💡 Suggestions to Improve Your Habits")
    for suggestion in habit_data["suggestions"]:
        st.success(suggestion)

    st.caption(
        "Habit analysis is based on saved workout records from the last "
        "28 days. It is a descriptive, rule-based analysis."
    )

    st.divider()
    st.header("⏰ Smart Workout Reminders & Notifications")
    st.write(
        "Get personalized workout reminder messages to help "
        "maintain your fitness routine and consistency."
    )

    reminder_enabled = st.checkbox(
        "Enable workout reminders",
        value=True,
        key=f"reminder_enabled_{username}"
    )
    preferred_time = st.selectbox(
        "Choose your preferred workout time",
        ["Morning", "Afternoon", "Evening"],
        key=f"reminder_time_{username}"
    )

    if st.button("🔔 Generate My Workout Reminder"):
        reminder_data = generate_workout_reminder(
            history, profile["fitness_goal"], preferred_time, reminder_enabled
        )
        st.session_state.workout_reminder = reminder_data

    if "workout_reminder" in st.session_state:
        reminder_data = st.session_state.workout_reminder
        st.subheader("📢 Your Personalized Reminder")
        if reminder_data["enabled"]:
            st.success(reminder_data["status"])
            st.info(reminder_data["message"])
            st.write(f'**Preferred Workout Time:** {reminder_data["preferred_time"]}')
        else:
            st.warning(reminder_data["message"])

    st.caption(
        "These are in-app reminder messages. Automatic push notifications "
        "and background alerts are not enabled."
    )

    st.divider()
    st.header("🎯 Personalized Fitness Recommendations")
    history_recommendations = generate_history_recommendations(
        history,
        profile["fitness_goal"],
        profile["fitness_level"],
        profile["preferred_duration"]
    )
    for recommendation in history_recommendations:
        st.info(f"💡 {recommendation}")


# ============================== ANALYTICS & REPORTS ==============================

elif selected_page == "📊 Analytics & Reports":
    st.title("📊 Analytics & Reports")
    st.write(
        "Track your workout performance and monitor "
        "your fitness activity over time."
    )

    if history:
        analytics = calculate_fitness_analytics(history)

        st.subheader("🧠 Smart Workout Progress Insights")
        insights = analytics["insights"]
        st.write(
            "Compare your latest 7 days of fitness activity "
            "with the previous 7 days."
        )

        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Workout Change",
            f'{insights["workout_change"]}%'
            if insights["workout_change"] is not None else "No previous data"
        )
        c2.metric(
            "Calorie Change",
            f'{insights["calorie_change"]}%'
            if insights["calorie_change"] is not None else "No previous data"
        )
        c3.metric(
            "Duration Change",
            f'{insights["duration_change"]}%'
            if insights["duration_change"] is not None else "No previous data"
        )

        st.write("🏆 **Most Frequently Performed Category**")
        st.success(insights["most_common_category"])

        st.subheader("📅 Recent 7-Day Activity")
        c1, c2, c3 = st.columns(3)
        c1.metric("Workouts", insights["recent_workouts"])
        c2.metric("Calories Burned", f'{insights["recent_calories"]} kcal')
        c3.metric("Workout Duration", f'{insights["recent_duration"]} min')

        st.subheader("📊 Previous 7-Day Activity")
        c1, c2, c3 = st.columns(3)
        c1.metric("Workouts", insights["previous_workouts"])
        c2.metric("Calories Burned", f'{insights["previous_calories"]} kcal')
        c3.metric("Workout Duration", f'{insights["previous_duration"]} min')

        st.divider()
        st.subheader("🏆 AI-Based Workout Performance Evaluation")
        performance = evaluate_workout_performance(history)
        st.write(
            "Evaluate your saved workout activity over the last 30 days. "
            "Your score is based on workout consistency, frequency, "
            "duration and estimated calorie expenditure."
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("Performance Score", f'{performance["score"]}/100')
        c2.metric("Performance Level", performance["level"])
        c3.metric("Active Days", performance.get("active_days", 0))
        st.progress(performance["score"] / 100)

        st.subheader("💪 Your Fitness Strengths")
        for item in performance["strengths"]:
            st.success(item)
        st.subheader("🎯 Areas for Improvement")
        for item in performance["improvements"]:
            st.info(item)
        st.subheader("💡 Personalized Performance Recommendations")
        for item in performance["recommendations"]:
            st.write("•", item)
        st.caption(
            "Note: This is a rule-based fitness performance evaluation, "
            "not a medical assessment or an ML-generated prediction."
        )

        st.divider()
        st.subheader("📈 Overall Fitness Summary")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Workouts", analytics["total_workouts"])
        c2.metric("Total Calories Burned", f'{analytics["total_calories"]:.0f} kcal')
        c3.metric("Total Workout Duration", f'{analytics["total_duration"]:.0f} min')
        c4.metric("Average Calories / Workout", f'{analytics["average_calories"]:.0f} kcal')

        st.subheader("🏋️ Workout Category Distribution")
        category_data = analytics["category_counts"]
        if category_data:
            category_df = pd.DataFrame(
                list(category_data.items()),
                columns=["Workout Category", "Number of Workouts"]
            )
            st.bar_chart(
                category_df, x="Workout Category", y="Number of Workouts"
            )

        st.subheader("📅 Daily Workout Progress")
        daily_data = analytics["daily_workouts"]
        if daily_data:
            daily_df = pd.DataFrame(
                list(daily_data.items()), columns=["Date", "Workouts"]
            )
            daily_df["Date"] = pd.to_datetime(daily_df["Date"])
            st.line_chart(daily_df, x="Date", y="Workouts")

        st.subheader("🔥 Daily Calories Burned")
        calorie_data = analytics["daily_calories"]
        if calorie_data:
            calorie_df = pd.DataFrame(
                list(calorie_data.items()), columns=["Date", "Calories"]
            )
            calorie_df["Date"] = pd.to_datetime(calorie_df["Date"])
            st.bar_chart(calorie_df, x="Date", y="Calories")
    else:
        st.info("Save some workouts to start viewing your fitness analytics!")

    st.divider()
    st.header("📊 Weekly and Monthly Fitness Reports")
    report_period = st.selectbox(
        "Select Report Period", ["Weekly", "Monthly"],
        key="fitness_report_period"
    )
    report = generate_fitness_report(history, report_period)
    st.caption(
        f"Report period: {report['start_date']} to {report['end_date']}"
    )

    if report["total_workouts"] == 0:
        st.info(
            "No workout records found for this period. "
            "Save some workouts to generate your report."
        )
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Workouts", report["total_workouts"])
        c2.metric("Calories Burned", f"{report['total_calories']} kcal")
        c3.metric("Workout Duration", f"{report['total_duration']} min")
        c4, c5 = st.columns(2)
        c4.metric("Average Calories per Workout", f"{report['average_calories']} kcal")
        c5.metric("Average Workout Duration", f"{report['average_duration']} min")
        st.subheader("Workout Category Distribution")
        if report["categories"]:
            category_data = pd.DataFrame(
                list(report["categories"].items()),
                columns=["Workout Category", "Number of Workouts"]
            )
            st.bar_chart(category_data.set_index("Workout Category"))


# ============================== WORKOUT HISTORY ==============================

elif selected_page == "📋 Workout History":
    st.title("📋 Workout History")
    st.write("Review, search, filter and download your saved workout records.")

    if history:
        st.subheader("My Workout History")
        display_rows = []
        for row in history:
            stored_date, workout, category, row_duration, row_weight, row_calories = row
            # Timestamps are saved as India local time; display them as stored.
            try:
                display_date = datetime.strptime(
                    str(stored_date), "%Y-%m-%d %H:%M"
                ).strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                display_date = str(stored_date)

            display_rows.append({
                "Date (IST)": display_date,
                "Workout": workout,
                "Category": category,
                "Duration (minutes)": row_duration,
                "Weight (kg)": row_weight,
                "Calories Burned": row_calories
            })

        workout_df = pd.DataFrame(display_rows)
        st.dataframe(workout_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("🔎 Advanced Workout History")
        search_text = st.text_input(
            "Search by workout name",
            placeholder="Example: running, cycling, yoga"
        )
        categories = ["All Categories"] + sorted(
            workout_df["Category"].dropna().astype(str).unique().tolist()
        )
        selected_category = st.selectbox(
            "Filter by workout category", categories
        )
        filtered_df = workout_df.copy()

        if search_text:
            filtered_df = filtered_df[
                filtered_df["Workout"].astype(str).str.contains(
                    search_text, case=False, na=False
                )
            ]
        if selected_category != "All Categories":
            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        st.subheader("Filtered Workout Records")
        st.write(f"Matching records: {len(filtered_df)}")
        st.dataframe(
            filtered_df, use_container_width=True, hide_index=True
        )
        if filtered_df.empty:
            st.info("No workouts match your search or selected category.")

        st.divider()
        st.header("🔥 Workout Streak Tracker")
        streak_data = calculate_workout_streak(history)
        c1, c2, c3 = st.columns(3)
        c1.metric("Current Streak", f'{streak_data["current_streak"]} days')
        c2.metric("Longest Streak", f'{streak_data["longest_streak"]} days')
        c3.metric("Active Workout Days", streak_data["active_days"])

        if streak_data["last_workout_date"]:
            st.success(f'Last workout recorded: {streak_data["last_workout_date"]}')
        else:
            st.info("Save your first workout to start your streak!")

        st.divider()
        st.header("📥 Download Your Fitness Report")
        csv_data = workout_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Workout History (CSV)",
            data=csv_data,
            file_name="fitness_workout_report.csv",
            mime="text/csv"
        )
        st.success("Your fitness report is ready to download.")
    else:
        st.info("No workouts saved yet. Record a workout to see your history.")


# ============================== MY PROFILE ==============================

elif selected_page == "👤 My Profile":
    st.title("👤 My Fitness Profile")

    st.subheader("Personal Information")
    c1, c2 = st.columns(2)
    with c1:
        st.text_input(
            "Full Name", value=st.session_state.name, disabled=True,
            key="profile_full_name"
        )
    with c2:
        st.text_input(
            "Username", value=st.session_state.username, disabled=True,
            key="profile_username"
        )
    st.success("Your personal fitness profile is active!")

    st.divider()
    st.subheader("🎯 My Fitness Preferences")

    goal_options = [
        "Weight Loss", "Muscle Gain", "General Fitness",
        "Flexibility", "Improve Endurance"
    ]
    level_options = ["Beginner", "Intermediate", "Advanced"]
    saved_goal = profile["fitness_goal"]
    saved_level = profile["fitness_level"]
    saved_duration = profile["preferred_duration"]

    goal_index = goal_options.index(saved_goal) if saved_goal in goal_options else 2
    level_index = level_options.index(saved_level) if saved_level in level_options else 0

    fitness_goal = st.selectbox(
        "What is your fitness goal?",
        goal_options, index=goal_index, key=f"saved_goal_{username}"
    )
    fitness_level = st.selectbox(
        "Select your fitness experience",
        level_options, index=level_index, key=f"saved_level_{username}"
    )
    
    preferred_duration = st.slider(
        "Preferred workout duration (minutes)",
        min_value=10,
        max_value=120,
        value=max(10, min(120, int(saved_duration))),
        step=5,
        key=f"saved_duration_{username}"
    )

    body_weight = st.number_input(
        "Body Weight (kg)",
        min_value=20.0,
        max_value=300.0,
        value=float(saved_weight) if saved_weight is not None else 60.0,
        step=0.5,
        key=f"saved_weight_{username}"
    )

    if st.button("💾 Save Fitness Preferences"):
        save_fitness_profile(
            username,
            fitness_goal,
            fitness_level,
            preferred_duration,
            body_weight
        )
        st.success("Your fitness preferences have been saved!")
        st.rerun()

    st.divider()
    st.subheader("📋 Your Fitness Profile Summary")
    st.write(f"🎯 **Fitness Goal:** {fitness_goal}")
    st.write(f"🏋️ **Experience Level:** {fitness_level}")
    st.write(f"⏱️ **Preferred Duration:** {preferred_duration} minutes")
    st.write(f"⚖️ **Body Weight:** {body_weight} kg")

   
    # -----------------------------------------
    # INTELLIGENT WORKOUT SCHEDULING
    # -----------------------------------------

    st.subheader("🤖 Intelligent Workout Scheduling")

    st.write(
        "Get a personalized weekly workout schedule using "
        "your fitness goal, experience level and workout history."
    )

    schedule_days = st.slider(
        "Choose workout days for intelligent scheduling",
        min_value=1,
        max_value=7,
        value=5,
        key=f"smart_schedule_days_{username}"
    )

    st.caption(
        f"Your intelligent schedule will include "
        f"{schedule_days} workout days and "
        f"{7 - schedule_days} rest/recovery days."
    )

    if st.button("🤖 Generate Intelligent Workout Schedule"):

        try:
            schedule_data = recommend_workout_schedule(
                history,
                profile["fitness_goal"],
                profile["fitness_level"],
                schedule_days
            )

            st.session_state.smart_schedule = schedule_data
            st.session_state.smart_schedule_username = username

            st.success(
                "Your intelligent workout schedule is ready!"
            )

        except Exception as e:
            st.error(
                f"Unable to generate schedule: {e}"
            )

    # Display schedule only for the current user.
    if (
        "smart_schedule" in st.session_state
        and st.session_state.get("smart_schedule_username") == username
    ):

        schedule_data = st.session_state.smart_schedule

        st.subheader("🏋️ Your Recommended Weekly Schedule")

        st.write(
            f"**Fitness Goal:** {profile['fitness_goal']}"
        )

        st.write(
            f"**Experience Level:** {profile['fitness_level']}"
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Workout Days",
            len(schedule_data["recommended_workout_days"])
        )

        c2.metric(
            "Rest Days",
            len(schedule_data["recommended_rest_days"])
        )

        st.divider()

        for day in schedule_data["schedule"]:

            with st.container(border=True):

                st.subheader(day["day"])

                if day["status"] == "Workout Day":

                    st.success("🏋️ Workout Day")

                    st.write(
                        f"**Category:** {day.get('category', 'Workout')}"
                    )

                    st.write(
                        f"**Recommended Activity:** {day['activity']}"
                    )

                    st.write(
                        f"**Suggested Duration:** "
                        f"{day['duration']} minutes"
                    )

                    st.caption(
                        "Historical workouts on this day: "
                        f"{day['historical_workouts']}"
                    )

                else:

                    st.info("🌿 Recovery / Rest Day")

                    st.write(day["activity"])

        st.divider()

        st.caption(
            "This schedule is a rule-based recommendation using "
            "historical activity patterns and saved fitness preferences. "
            "Adjust it according to your recovery and availability."
        )
