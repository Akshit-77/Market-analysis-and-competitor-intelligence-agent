import sys
import warnings
from datetime import datetime

from market_researcher.crew import MarketResearcher    

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

def run():
    """
    Run the crew.
    """
    company_name = input("Enter the company name for research: ")
    inputs = {
        "company": company_name,
        "date": datetime.now().strftime("%Y-%m-%d")
    }
    
    try:
        result = MarketResearcher().crew().kickoff(inputs=inputs)
        # print(result.raw)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")
    


if __name__ == "__main__":
    run()
