from datetime import datetime, timedelta


def adapt_workout_plan(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner",
    preferred_duration=30
):
    """
    Adapt workout recommendations using recent workout consistency
    and activity frequency.
    """

    today = datetime.now().date()
    last_7_days = today - timedelta(days=6)
    previous_7_days = today - timedelta(days=13)

    recent_workouts = []
    previous_workouts = []
    active_days = set()

    for row in workout_history:

        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if last_7_days <= workout_date <= today:
                recent_workouts.append(row)
                active_days.add(workout_date)

            elif previous_7_days <= workout_date < last_7_days:
                previous_workouts.append(row)

        except (ValueError, TypeError, IndexError):
            continue

    recent_count = len(recent_workouts)
    previous_count = len(previous_workouts)

    duration = int(preferred_duration)

    if recent_count == 0:
        adjustment = "Start Gradually"
        intensity = "Light"
        recommended_duration = min(duration, 20)
        reason = (
            "There are no workouts recorded in the last 7 days. "
            "Begin with manageable sessions."
        )
        recovery_tip = (
            "Start with light activity and allow your body "
            "time to adjust."
        )

    elif recent_count >= 6 or len(active_days) >= 6:
        adjustment = "Reduce"
        intensity = "Moderate"
        recommended_duration = max(15, duration - 10)
        reason = (
            "Your recent activity is very frequent. "
            "A little more recovery may help."
        )
        recovery_tip = (
            "Include rest days and pay attention to fatigue."
        )

    elif recent_count >= 3:
        adjustment = "Maintain"
        intensity = "Moderate"
        recommended_duration = duration
        reason = (
            "Your recent workout frequency is consistent. "
            "Continue at a manageable level."
        )
        recovery_tip = (
            "Maintain your routine and include recovery days."
        )

    else:
        adjustment = "Build Gradually"
        intensity = "Light to Moderate"
        recommended_duration = min(duration, 30)
        reason = (
            "Your recent workout frequency is relatively low. "
            "Build consistency gradually."
        )
        recovery_tip = (
            "Try adding one manageable workout session "
            "when you feel ready."
        )

    if previous_count > 0 and recent_count > previous_count:
        progress_note = (
            "Your workout frequency has increased compared "
            "with the previous week."
        )

    elif recent_count < previous_count:
        progress_note = (
            "Your workout frequency has decreased compared "
            "with the previous week."
        )

    else:
        progress_note = (
            "Your workout frequency is similar to the previous week."
        )

    return {
        "adjustment": adjustment,
        "intensity": intensity,
        "recommended_duration": recommended_duration,
        "recent_workouts": recent_count,
        "active_days": len(active_days),
        "fitness_goal": fitness_goal,
        "fitness_level": fitness_level,
        "reason": reason,
        "recovery_tip": recovery_tip,
        "progress_note": progress_note
    }
