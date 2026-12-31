from datetime import date, timedelta


def evaluate_workout_performance(workout_history):

    if not workout_history:
        return {
            "rating": 0,
            "level": "No Data",
            "score": 0,
            "strengths": ["Start recording your workouts to receive an evaluation."],
            "improvements": ["Begin with a manageable workout routine."],
            "recommendations": ["Try exercising for 20–30 minutes on 3 days each week."]
        }

    today = date.today()
    start_date = today - timedelta(days=29)

    recent_workouts = []

    for row in workout_history:
        try:
            workout_date = date.fromisoformat(str(row[0])[:10])

            if start_date <= workout_date <= today:
                recent_workouts.append(row)

        except (ValueError, TypeError):
            continue

    total_workouts = len(recent_workouts)

    if total_workouts == 0:
        return {
            "rating": 0,
            "level": "Insufficient Recent Activity",
            "score": 0,
            "strengths": ["You have saved workout records."],
            "improvements": ["Record workouts to evaluate your recent performance."],
            "recommendations": ["Start with a comfortable workout schedule."]
        }

    total_calories = sum(float(row[5] or 0) for row in recent_workouts)
    total_duration = sum(float(row[3] or 0) for row in recent_workouts)

    average_duration = total_duration / total_workouts
    average_calories = total_calories / total_workouts

    active_days = set(str(row[0])[:10] for row in recent_workouts)

    # Consistency score: 30 points
    consistency_score = min(len(active_days) / 12 * 30, 30)

    # Duration score: 30 points
    duration_score = min(average_duration / 60 * 30, 30)

    # Workout frequency score: 20 points
    frequency_score = min(total_workouts / 12 * 20, 20)

    # Calorie activity score: 20 points
    calorie_score = min(average_calories / 400 * 20, 20)

    score = round(
        consistency_score
        + duration_score
        + frequency_score
        + calorie_score
    )

    score = min(score, 100)

    if score >= 85:
        level = "Excellent"
    elif score >= 70:
        level = "Very Good"
    elif score >= 50:
        level = "Good"
    elif score >= 30:
        level = "Developing"
    else:
        level = "Needs Improvement"

    strengths = []
    improvements = []
    recommendations = []

    if len(active_days) >= 12:
        strengths.append("Excellent workout consistency.")
    else:
        improvements.append("Improve your weekly workout consistency.")
        recommendations.append("Aim for regular exercise throughout the week.")

    if average_duration >= 30:
        strengths.append("Good average workout duration.")
    else:
        improvements.append("Gradually increase workout duration.")
        recommendations.append("Try adding 5–10 minutes to suitable sessions.")

    if total_workouts >= 12:
        strengths.append("Strong workout frequency.")
    else:
        improvements.append("Increase workout frequency gradually.")
        recommendations.append("Set a realistic weekly workout target.")

    if average_calories >= 200:
        strengths.append("Good estimated calorie expenditure.")
    else:
        improvements.append("Explore suitable workout variety and intensity.")
        recommendations.append("Choose activities appropriate for your fitness level.")

    if not strengths:
        strengths.append("You have started building your fitness routine.")

    if not recommendations:
        recommendations.append("Maintain your current balanced fitness routine.")

    return {
        "rating": score,
        "level": level,
        "score": score,
        "total_workouts": total_workouts,
        "total_calories": round(total_calories, 2),
        "total_duration": round(total_duration, 2),
        "average_duration": round(average_duration, 2),
        "average_calories": round(average_calories, 2),
        "active_days": len(active_days),
        "strengths": strengths,
        "improvements": improvements,
        "recommendations": recommendations
    }
