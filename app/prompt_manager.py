from app.config import BASE_DIR


BOT_REGISTRY = {
    "restaurant": {
        "name": "Restaurant Assistant",
        "folder": "usecase_1_restaurant_rag"
    },
    "movie": {
        "name": "Movie Ticket Assistant",
        "folder": "usecase_2_movie_rag"
    },
    "it_helpdesk": {
        "name": "IT Helpdesk Assistant",
        "folder": "usecase_3_it_helpdesk_rag"
    },
    "credit_card": {
        "name": "Credit Card Assistant",
        "folder": "usecase_4_credit_card_rag"
    },
    "course_advisor": {
        "name": "College Course Advisor",
        "folder": "usecase_5_college_rag"
    }
}


class PromptManager:

    def __init__(self):

        self.prompts = {}

        self.load_prompts()

    def load_prompts(self):

        for bot_id, bot in BOT_REGISTRY.items():

            prompt_path = (
                BASE_DIR
                / bot["folder"]
                / "rag_prompt.txt"
            )

            if not prompt_path.is_file():

                raise FileNotFoundError(
                    f"Prompt file not found: {prompt_path}"
                )

            prompt = prompt_path.read_text(
                encoding="utf-8"
            ).strip()

            if not prompt:

                raise ValueError(
                    f"Empty prompt for bot: {bot_id}"
                )

            self.prompts[bot_id] = prompt

    def get_prompt(self, bot_id: str) -> str:

        if bot_id not in self.prompts:

            raise ValueError(
                f"Invalid bot ID: {bot_id}"
            )

        return self.prompts[bot_id]

    def get_bots(self) -> list[dict]:

        return [
            {
                "bot_id": bot_id,
                "name": bot["name"]
            }
            for bot_id, bot in BOT_REGISTRY.items()
        ]

    def is_valid_bot(self, bot_id: str) -> bool:

        return bot_id in BOT_REGISTRY


prompt_manager = PromptManager()