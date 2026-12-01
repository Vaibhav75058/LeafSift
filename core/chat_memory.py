from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4


class ChatMemory:

    def __init__(self, max_context_turns=10):

        if not isinstance(max_context_turns, int):
            raise ValueError("Invalid context limit.")

        if not 1 <= max_context_turns <= 30:
            raise ValueError(
                "Context limit must be between 1 and 30."
            )

        self.session_id = uuid4().hex

        self.max_context_turns = max_context_turns

        self.history = []


    def add_turn(self, question, response):

        if not isinstance(question, str):
            raise ValueError("Invalid question.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(response, dict):
            raise ValueError("Invalid response.")

        answer = response.get("answer")

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Answer cannot be empty.")

        turn = {

            "turn_id": len(self.history) + 1,

            "question": question.strip(),

            "response": deepcopy(response),

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()

        }

        self.history.append(turn)

        return deepcopy(turn)


    def get_history(self):

        return deepcopy(self.history)


    def get_context(self):

        recent_turns = self.history[
            -self.max_context_turns:
        ]

        context = []

        for turn in recent_turns:

            context.append({

                "question": turn["question"],

                "answer": turn["response"]["answer"]

            })

        return context


    def get_turn_count(self):

        return len(self.history)


    def get_statistics(self):

        total_tokens = 0
        total_response_time = 0

        for turn in self.history:

            response = turn["response"]

            total_tokens += (
                response.get("total_tokens") or 0
            )

            total_response_time += (
                response.get("response_time") or 0
            )

        count = self.get_turn_count()

        return {

            "session_id": self.session_id,

            "total_turns": count,

            "context_turns": min(
                count,
                self.max_context_turns
            ),

            "total_tokens": total_tokens,

            "total_response_time": round(
                total_response_time,
                2
            ),

            "average_response_time": round(
                total_response_time / count,
                2
            ) if count else 0

        }


    def clear(self):

        self.history.clear()

        self.session_id = uuid4().hex