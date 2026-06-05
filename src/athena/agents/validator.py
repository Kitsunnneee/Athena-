"""
Idea Validator Agent - Validates research ideas before investing time.

This agent performs comprehensive validation including:
- Novelty check (is this already done?)
- Feasibility analysis (can this actually be done?)
- Resource estimation (time, compute, data requirements)
- Risk assessment (what could go wrong?)
- Ethical considerations
- Sanity checks (does this make sense?)
"""

from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from enum import Enum

from ..core.llm_interface import LLMRouter, Message


class ValidationLevel(str, Enum):
    """Validation strictness level"""
    QUICK = "quick"  # Fast sanity check (~30 seconds)
    STANDARD = "standard"  # Thorough validation (~2 minutes)
    DEEP = "deep"  # Exhaustive analysis (~5+ minutes)


class RiskLevel(str, Enum):
    """Risk assessment"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ValidationResult(BaseModel):
    """Result of idea validation"""

    # Overall assessment
    is_viable: bool = Field(description="Whether the idea is worth pursuing")
    confidence: float = Field(description="Confidence in assessment (0-1)", ge=0, le=1)

    # Novelty check
    novelty_score: float = Field(description="How novel is this idea (0-1)", ge=0, le=1)
    similar_work: List[str] = Field(
        default_factory=list,
        description="Known similar work or approaches"
    )

    # Feasibility
    is_feasible: bool = Field(description="Whether this can actually be done")
    feasibility_concerns: List[str] = Field(
        default_factory=list,
        description="Concerns about feasibility"
    )

    # Resource estimation
    estimated_time: str = Field(description="Estimated time (e.g., '2-4 weeks')")
    compute_requirements: str = Field(description="Compute needs")
    data_requirements: str = Field(description="Data needs")
    skill_requirements: List[str] = Field(
        default_factory=list,
        description="Required skills/knowledge"
    )

    # Risk assessment
    overall_risk: RiskLevel
    risks: List[Dict[str, str]] = Field(
        default_factory=list,
        description="List of risks with mitigation strategies"
    )

    # Sanity checks
    sanity_checks_passed: bool = Field(description="Whether basic sanity checks passed")
    sanity_warnings: List[str] = Field(
        default_factory=list,
        description="Sanity check warnings"
    )

    # Ethical considerations
    ethical_concerns: List[str] = Field(
        default_factory=list,
        description="Ethical issues to consider"
    )

    # Recommendations
    recommendations: List[str] = Field(
        default_factory=list,
        description="Recommended next steps"
    )
    alternatives: List[str] = Field(
        default_factory=list,
        description="Alternative approaches to consider"
    )

    # Detailed reasoning
    reasoning: str = Field(description="Detailed explanation of the assessment")


class IdeaValidator:
    """
    Agent that validates research ideas through multiple lenses.

    Performs:
    1. Sanity checks - basic logic and consistency
    2. Novelty assessment - is this already done?
    3. Feasibility analysis - can this be done?
    4. Resource estimation - what's needed?
    5. Risk identification - what could go wrong?
    6. Ethical review - any concerns?
    """

    def __init__(self, llm_router: LLMRouter):
        self.llm_router = llm_router

    async def validate_idea(
        self,
        idea: str,
        context: Optional[str] = None,
        domain: Optional[str] = None,
        level: ValidationLevel = ValidationLevel.STANDARD
    ) -> ValidationResult:
        """
        Validate a research idea.

        Args:
            idea: The research idea to validate
            context: Additional context about the idea
            domain: Research domain (e.g., "machine learning", "biology")
            level: Validation depth

        Returns:
            ValidationResult with comprehensive assessment
        """

        # Build validation prompt
        prompt = self._build_validation_prompt(idea, context, domain, level)

        # Use reasoning model for deep analysis
        model_name = "deepseek-r1-70b" if level == ValidationLevel.DEEP else "qwen-2.5-32b"

        messages = [
            Message(role="system", content=self._get_system_prompt()),
            Message(role="user", content=prompt)
        ]

        response = await self.llm_router.generate(messages, model_name=model_name)

        # Parse structured response
        result = self._parse_validation_response(response.content)

        return result

    def _get_system_prompt(self) -> str:
        """Get system prompt for validator agent"""
        return """You are an expert research idea validator. Your job is to critically evaluate research ideas before significant time/resources are invested.

You perform rigorous validation across multiple dimensions:

1. SANITY CHECKS - Basic logic and consistency
   - Does the idea make fundamental sense?
   - Are there obvious logical contradictions?
   - Are assumptions reasonable?
   - Is the problem actually solvable in principle?

2. NOVELTY ASSESSMENT
   - Has this been done before?
   - What similar work exists?
   - What's actually new here?
   - Is incremental improvement worth the effort?

3. FEASIBILITY ANALYSIS
   - Can this actually be implemented?
   - Are required resources available?
   - Are there technical blockers?
   - Is timeline realistic?

4. RESOURCE ESTIMATION
   - How much time will this take?
   - What compute is needed?
   - What data is required?
   - What skills are necessary?

5. RISK IDENTIFICATION
   - What could go wrong?
   - What are failure modes?
   - What dependencies exist?
   - What's the probability of success?

6. ETHICAL CONSIDERATIONS
   - Are there ethical concerns?
   - Potential misuse?
   - Societal impact?
   - Fairness/bias issues?

Be CRITICAL but CONSTRUCTIVE. If an idea has flaws, explain them clearly and suggest alternatives.

Output your analysis in this EXACT JSON structure:
{
    "is_viable": bool,
    "confidence": float (0-1),
    "novelty_score": float (0-1),
    "similar_work": [list of similar approaches],
    "is_feasible": bool,
    "feasibility_concerns": [list of concerns],
    "estimated_time": "string",
    "compute_requirements": "string",
    "data_requirements": "string",
    "skill_requirements": [list],
    "overall_risk": "low|medium|high|critical",
    "risks": [{"risk": "...", "mitigation": "..."}],
    "sanity_checks_passed": bool,
    "sanity_warnings": [list],
    "ethical_concerns": [list],
    "recommendations": [list],
    "alternatives": [list],
    "reasoning": "detailed explanation"
}"""

    def _build_validation_prompt(
        self,
        idea: str,
        context: Optional[str],
        domain: Optional[str],
        level: ValidationLevel
    ) -> str:
        """Build validation prompt"""

        prompt = f"""Validate this research idea:

**Idea**: {idea}
"""

        if context:
            prompt += f"\n**Context**: {context}\n"

        if domain:
            prompt += f"\n**Domain**: {domain}\n"

        validation_instructions = {
            ValidationLevel.QUICK: "Perform a QUICK sanity check (focus on major red flags only)",
            ValidationLevel.STANDARD: "Perform a STANDARD validation (thorough but efficient)",
            ValidationLevel.DEEP: "Perform a DEEP validation (exhaustive, consider edge cases)"
        }

        prompt += f"\n**Validation Level**: {validation_instructions[level]}\n"

        prompt += """
Evaluate the idea across all dimensions:
1. Sanity checks - does this make basic sense?
2. Novelty - is this new or already done?
3. Feasibility - can this actually be implemented?
4. Resources - what's needed (time, compute, data, skills)?
5. Risks - what could go wrong?
6. Ethics - any ethical concerns?

Be BRUTALLY HONEST. If the idea has fatal flaws, say so directly.

Output your analysis as JSON following the specified structure.
"""

        return prompt

    def _parse_validation_response(self, response: str) -> ValidationResult:
        """Parse LLM response into ValidationResult"""
        import json
        import re

        # Extract JSON from response (LLM might add explanation before/after)
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if not json_match:
            # Fallback: try to parse entire response
            try:
                data = json.loads(response)
            except json.JSONDecodeError:
                # If parsing fails completely, return conservative default
                return ValidationResult(
                    is_viable=False,
                    confidence=0.3,
                    novelty_score=0.5,
                    is_feasible=False,
                    estimated_time="Unknown",
                    compute_requirements="Unknown",
                    data_requirements="Unknown",
                    overall_risk=RiskLevel.HIGH,
                    sanity_checks_passed=False,
                    sanity_warnings=["Failed to parse validation response"],
                    reasoning="Could not parse LLM output. Manual review required."
                )
        else:
            data = json.loads(json_match.group(0))

        # Convert to ValidationResult
        return ValidationResult(**data)

    async def quick_sanity_check(self, idea: str) -> Dict[str, any]:
        """
        Ultra-fast sanity check (<30 seconds).

        Returns:
            dict with 'passed', 'warnings', 'fatal_flaws'
        """
        prompt = f"""Quick sanity check for this research idea:

"{idea}"

Answer these questions:
1. Does this make basic logical sense?
2. Are there obvious contradictions?
3. Is this physically/mathematically possible?
4. Are the assumptions reasonable?

Output JSON:
{{
    "passed": bool,
    "warnings": [list of concerns],
    "fatal_flaws": [list of critical issues],
    "brief_assessment": "1-2 sentence summary"
}}
"""

        messages = [Message(role="user", content=prompt)]

        # Use fast model for quick check
        response = await self.llm_router.generate(messages, model_name="llama-3.2-3b")

        import json
        return json.loads(response.content)


# Example usage function
async def example_usage():
    """Example of how to use IdeaValidator"""
    from ..core.llm_interface import LLMRouter, LLMProvider, ModelConfig
    from ..core.ollama_provider import OllamaProvider
    from ..core.lmstudio_provider import LMStudioProvider

    # Initialize LLM router
    router = LLMRouter()

    # Register Ollama provider
    ollama = OllamaProvider()
    router.register_provider(LLMProvider.OLLAMA, ollama)

    # Register LMStudio provider (optional)
    lmstudio = LMStudioProvider()
    router.register_provider(LLMProvider.LMSTUDIO, lmstudio)

    # Register models
    router.register_model("llama-3.2-3b", ModelConfig(
        provider=LLMProvider.OLLAMA,
        model_name="llama3.2:3b",
        temperature=0.7
    ))

    router.register_model("deepseek-r1-70b", ModelConfig(
        provider=LLMProvider.OLLAMA,
        model_name="deepseek-r1:70b",
        temperature=0.7
    ))

    # Create validator
    validator = IdeaValidator(router)

    # Validate an idea
    idea = "Use attention mechanisms to improve protein folding prediction accuracy by 15%"

    result = await validator.validate_idea(
        idea=idea,
        domain="computational biology",
        level=ValidationLevel.STANDARD
    )

    print(f"Viable: {result.is_viable}")
    print(f"Confidence: {result.confidence}")
    print(f"Novelty: {result.novelty_score}")
    print(f"Feasible: {result.is_feasible}")
    print(f"Risk: {result.overall_risk}")
    print(f"\nReasoning: {result.reasoning}")
