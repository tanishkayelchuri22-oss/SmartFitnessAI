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
        min_value=10, max_value=120,
        value=max(10, min(120, int(saved_duration))),
        step=5, key=f"saved_duration_{username}"
    )

    if st.button("💾 Save Fitness Preferences"):
        save_fitness_profile(
            username, fitness_goal, fitness_level, preferred_duration
        )
        st.success("Your fitness preferences have been saved!")
        st.rerun()

    st.divider()
    st.subheader("📋 Your Fitness Profile Summary")
    st.write(f"🎯 **Fitness Goal:** {fitness_goal}")
    st.write(f"🏋️ **Experience Level:** {fitness_level}")
    st.write(f"⏱️ **Preferred Duration:** {preferred_duration} minutes")

