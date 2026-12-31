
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
