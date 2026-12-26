class UserProfile:
    def __init__(
        self,
        skills,
        work_life_balance=70,
        culture_values=70,
        career_opp=70,
        comp_benefits=70,
    ):
        if isinstance(skills, str):
            skills = skills.replace(";", ",").split(",")
        elif skills is None:
            skills = []

        self.skills = {
            str(skill).strip().casefold()
            for skill in skills
            if skill is not None and str(skill).strip()
        }
        self.preferences = {
            "work_life_balance": work_life_balance,
            "culture_values": culture_values,
            "career_opp": career_opp,
            "comp_benefits": comp_benefits,
        }

        for attribute, value in self.preferences.items():
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not 0 <= value <= 100
            ):
                raise ValueError(f"{attribute} must be a number between 0 and 100.")

    def get_preferences(self):
        return self.preferences

    def get_skills(self):
        return self.skills
