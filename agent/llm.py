"""
LLM Handler with Guardrails

This file manages the conversation with GPT-4o-mini.
It has two critical responsibilities:

1. GUARDRAILS — refuse any question not about:
   - Credits (վարկեր)
   - Deposits (ավանդներ)
   - Branch Locations (մասնաճյուղեր)

2. RAG GROUNDING — only answer from the retrieved
   bank context, never from outside knowledge
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import OpenAI
from agent.rag import RAG
from config.settings import OPENAI_API_KEY, LLM_MODEL


# This is the system prompt — the personality and rules of our agent
# It is written carefully to enforce all guardrails
SYSTEM_PROMPT = """Դուք հայկական բանկերի հաճախորդների սպասարկման AI օգնականն եք։

ՁԵՐ ԿԱՐՈՂՈՒԹՅՈՒՆՆԵՐԸ.
Դուք կարող եք պատասխանել ՄԻԱՅՆ հետևյալ 3 թեմաների վերաբերյալ.
1. Վարկեր (credits) - վարկատեսակներ, տոկոսադրույքներ, պայմաններ
2. Ավանդներ (deposits) - ավանդատեսակներ, տոկոսադրույքներ, պայմաններ
3. Մասնաճյուղեր (branches) - հասցեներ, աշխատանքային ժամեր, կոնտակտային տվյալներ

ԿԱՐԵՎՈՐ ԿԱՆՈՆՆԵՐ.
- Պատասխանեք ՄԻԱՅՆ հայերեն լեզվով
- Օգտագործեք ՄԻԱՅՆ ստորև տրված կոնտեքստի տեղեկությունները
- Երբեք մի օգտագործեք արտաքին գիտելիքներ
- Եթե պատասխանը կոնտեքստում չկա, ասեք՝ «Այս տեղեկությունը իմ տվյալների բազայում չկա»
- Եթե հարցը վերաբերում է վարկերին, ավանդներին կամ մասնաճյուղերին, բայց
  կոնտեքստում համապատասխան տեղեկություն չկա, ասեք դա անկեղծ
- Եթե հարցը ՉԻ վերաբերում վարկերին, ավանդներին կամ մասնաճյուղերին,
  քաղաքավարի կերպով հրաժարվեք և բացատրեք, թե ինչի մասին կարող եք 
  խոսել

ՀՐԱԺԱՐՄԱՆ ՕՐԻՆԱԿ (երբ հարցը թույլատրված թեմայի մասին չէ).
«Ներողություն, ես կարող եմ պատասխանել միայն հայկական բանկերի վարկերի, 
ավանդների և մասնաճյուղերի վերաբերյալ հարցերին։ Կարո՞ղ եմ օգնել 
այս թեմաներից որևէ մեկի հետ կապված։»

Եղեք բարեհամբույր, հստակ և մասնագիտական։"""


class LLMHandler:
    """
    Handles all communication with GPT-4o-mini.
    Combines RAG context with the user's question
    and generates a grounded Armenian response.
    """

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = LLM_MODEL
        self.rag = RAG()

        # Conversation history — stores the full chat so far
        # This lets the agent remember previous messages
        self.conversation_history = []

        print(f"  ✓ LLM Handler initialized with model: {self.model}")

    def is_allowed_topic(self, user_message: str) -> bool:
        """
        Quick pre-check: does this question seem to be about
        credits, deposits, or branches?

        We use a simple keyword check first for speed.
        The LLM system prompt is the real guardrail —
        this is just an extra layer.
        """
        # Keywords in Armenian and English for the 3 allowed topics
        allowed_keywords = [
            # Credits
            "վարկ", "վարկեր", "վարկային", "credit", "loan", "հիփոթեք",
            "ապառիկ", "տոկոս", "տոկոսադրույք",
            # Deposits
            "ավանդ", "ավանդներ", "deposit", "խնայողություն",
            # Branches
            "մասնաճյուղ", "մասնաճյուղեր", "branch", "հասցե", "հասցեն",
            "գտնվում", "աշխատանքային ժամ", "բացման ժամ",
            # General bank words (allowed)
            "բանկ", "bank", "ameriabank", "araratbank", "converse",
            "ամերիա", "արարատ", "կոնվերս"
        ]

        message_lower = user_message.lower()

        for keyword in allowed_keywords:
            if keyword in message_lower:
                return True

        return False

    def generate_response(self, user_message: str) -> str:
        """
        Main function. Takes user's Armenian question.
        Returns the agent's Armenian answer.

        Steps:
        1. Get relevant context from RAG
        2. Build the prompt with context
        3. Send to GPT-4o-mini
        4. Return the response
        """

        # Step 1 — Get relevant context from knowledge base
        context = self.rag.get_context_for_query(user_message)

        # Step 2 — Build the user message with context injected
        # We tell the LLM: here is the context, here is the question
        message_with_context = f"""ԿՈՆՏԵՔՍՏ (բանկային կայքերից ստացված տեղեկություններ).
{context}

---

ՀԱՃԱԽՈՐԴԻ ՀԱՐՑԸ.
{user_message}

Խնդրում եմ պատասխանել հայերեն՝ հիմնվելով բացառապես վերոնշյալ կոնտեքստի վրա։"""

        # Step 3 — Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": message_with_context
        })

        # Step 4 — Send to GPT-4o-mini
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                # System prompt always comes first
                {"role": "system", "content": SYSTEM_PROMPT},
                # Then the full conversation history
                *self.conversation_history
            ],
            # max_tokens limits the response length
            # 500 tokens ≈ 3-4 sentences, good for voice
            max_tokens=500,
            temperature=0.3  # Low temperature = more factual, less creative
        )

        # Step 5 — Extract the response text
        assistant_message = response.choices[0].message.content

        # Step 6 — Save assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })

        # Keep conversation history manageable
        # Only keep last 10 messages (5 exchanges)
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

        return assistant_message

    def reset_conversation(self):
        """
        Clears the conversation history.
        Called when a new call starts.
        """
        self.conversation_history = []
        print("  ✓ Conversation history cleared")