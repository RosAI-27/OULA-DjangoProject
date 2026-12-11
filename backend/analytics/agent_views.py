from rest_framework.response import Response
from rest_framework.views import APIView

from .agent.agent import poser_question


class AgentQuestionView(APIView):
    """Accepts a question and returns a response."""

    authentication_classes = []
    permission_classes = []

    def post(self, request):
        question = str(request.data.get("question", "")).strip()
        if not question:
            return Response({"erreur": "The question is empty."}, status=400)
        if len(question) > 1000:
            return Response({"erreur": "The question is too long (maximum 1,000 characters)."}, status=400)

        historique = request.data.get("history", [])
        if not isinstance(historique, list):
            return Response({"erreur": "Conversation history must be a list."}, status=400)
        if len(historique) > 8:
            return Response({"erreur": "Conversation history is too long."}, status=400)
        for message in historique:
            if not isinstance(message, dict):
                return Response({"erreur": "Each history item must be an object."}, status=400)
            if message.get("role") not in ("user", "assistant"):
                return Response({"erreur": "History roles must be user or assistant."}, status=400)
            if not isinstance(message.get("content"), str) or len(message["content"]) > 1000:
                return Response({"erreur": "Each history message must contain up to 1,000 characters."}, status=400)

        try:
            reponse = poser_question(question, historique)
        except Exception as e:
            print("Agent error:", repr(e))  # visible in the server terminal
            return Response(
                {"erreur": "The assistant took too long to respond. Please try again or check your connection."},
                status=502,
            )
        return Response({"reponse": reponse})