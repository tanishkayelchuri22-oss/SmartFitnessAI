
def calculate_goal_progress(
    target_workouts,
    target_calories,
    target_duration,
    actual_workouts,
    actual_calories,
    actual_duration
):
    """
    Calculate fitness goal completion percentages.
    """

    def percentage(actual, target):
        if target <= 0:
            return 0

        return min(round((actual / target) * 100, 1), 100)

    workout_progress = percentage(
        actual_workouts,
        target_workouts
    )

    calorie_progress = percentage(
        actual_calories,
        target_calories
    )

    duration_progress = percentage(
        actual_duration,
        target_duration
    )

    overall_progress = round(
        (
            workout_progress
            + calorie_progress
            + duration_progress
        ) / 3,
        1
    )

    return {
        "workout_progress": workout_progress,
        "calorie_progress": calorie_progress,
        "duration_progress": duration_progress,
        "overall_progress": overall_progress
    }

