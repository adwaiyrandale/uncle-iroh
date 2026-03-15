from typing import Optional
from pydantic import BaseModel
from datetime import datetime

from agents.stoic_agent import StoicAgent
from agents.taoist_agent import TaoistAgent
from agents.samurai_agent import SamuraiAgent
from agents.existential_agent import ExistentialAgent
from agents.jungian_agent import JungianAgent
from agents.moderator import ModeratorAgent
from agents.iroh_mediator import IrohMediatorAgent
from retrieval.classifier import ThemeClassifier


class CouncilState(BaseModel):
    question: str
    theme: str = ""
    weights: dict = {}
    passages: dict = {}
    positions: dict = {}
    debate_history: list = []
    alliances: dict = {}
    round: int = 0
    moderator_summary: dict = {}
    final_answer: str = ""


PHILOSOPHY_COLLECTIONS = {
    "stoic": "stoic_passages",
    "taoist": "taoist_passages",
    "samurai": "samurai_passages",
    "existential": "existential_passages",
    "jungian": "jungian_passages"
}


class CouncilOrchestrator:
    """Orchestrates the philosophical council debate"""
    
    def __init__(
        self,
        embedder=None,
        vector_client=None,
        max_rounds: int = 3
    ):
        self.embedder = embedder
        self.vector_client = vector_client
        self.max_rounds = max_rounds
        
        self.classifier = ThemeClassifier()
        self.moderator = ModeratorAgent()
        self.iroh = IrohMediatorAgent()
        
        self.agents = {
            "Stoic": StoicAgent(),
            "Taoist": TaoistAgent(),
            "Samurai": SamuraiAgent(),
            "Existential": ExistentialAgent(),
            "Jungian": JungianAgent()
        }
        
        self.alliances = {
            "Stoic": ["Samurai"],
            "Taoist": ["Jungian"],
            "Samurai": ["Stoic"],
            "Existential": ["Jungian"],
            "Jungian": ["Taoist"]
        }
    
    async def run_council(self, question: str) -> dict:
        """Run the full council pipeline"""
        
        state = CouncilState(question=question)
        
        # Step 1: Classify theme
        state.theme, state.weights = self.classifier.classify(question)
        
        # Step 2: Retrieve passages (mock for now)
        state.passages = self._retrieve_passages(question, state.weights)
        
        # Step 3: Generate initial positions (parallel)
        state.positions = await self._generate_positions(question, state.passages)
        
        # Step 4: Debate rounds
        for round_num in range(1, self.max_rounds + 1):
            state.round = round_num
            state.debate_history.append({"round": round_num})
            
            # Each agent responds
            round_responses = await self._debate_round(
                question,
                state.positions,
                state.debate_history[:-1]
            )
            
            # Update positions and history
            for agent, response in round_responses.items():
                state.positions[agent] = response
                state.debate_history[-1][agent] = response
            
            # Check for early consensus
            if self._has_consensus(state.positions):
                break
        
        # Step 5: Moderator summary
        state.moderator_summary = self.moderator.summarize_debate(
            question,
            state.positions,
            state.debate_history
        )
        
        # Step 6: Iroh synthesis
        state.final_answer = self.iroh.synthesize(
            question,
            state.moderator_summary,
            state.debate_history
        )
        
        return {
            "answer": state.final_answer,
            "theme": state.theme,
            "summary": state.moderator_summary,
            "debate": state.debate_history
        }
    
    def _retrieve_passages(self, question: str, weights: dict) -> dict:
        """Retrieve passages per philosophy (mock)"""
        passages = {}
        for philosophy, weight in weights.items():
            if weight > 0:
                passages[philosophy] = [
                    {
                        "book_title": f"Sample {philosophy.title()} Text",
                        "text": f"Retrieved passage about {question} from {philosophy} tradition..."
                    }
                ]
        return passages
    
    async def _generate_positions(self, question: str, passages: dict) -> dict:
        """Generate initial positions in parallel"""
        positions = {}
        for name, agent in self.agents.items():
            philosophy = name.lower()
            agent_passages = passages.get(philosophy, [])
            positions[name] = agent.generate_position(question, agent_passages)
        return positions
    
    async def _debate_round(
        self,
        question: str,
        current_positions: dict,
        history: list
    ) -> dict:
        """Run one debate round"""
        responses = {}
        
        # Find allies for each agent
        for name, agent in self.agents.items():
            allies = self.alliances.get(name, [])
            allies_positions = {
                k: v for k, v in current_positions.items() if k in allies
            }
            
            # Get non-allies as "opposition"
            opposition_positions = {
                k: v for k, v in current_positions.items() if k not in allies and k != name
            }
            
            # Combine: support allies, respond to opposition
            other_positions = {**allies_positions, **opposition_positions}
            responses[name] = agent.respond_to_debate(question, other_positions, history)
        
        return responses
    
    def _has_consensus(self, positions: dict) -> bool:
        """Check if agents have reached consensus (simplified)"""
        if len(positions) < 2:
            return True
        return False
