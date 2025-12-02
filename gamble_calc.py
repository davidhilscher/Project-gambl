"""Gambling Bet Size Calculator | Kelly Criterion + humanistic adj.
"""
from dataclasses import dataclass
import sys

@dataclass
class Profile:
    bankroll: float
    net_worth: float
    age: int
    marital_status: str
    kids: int
    risk_tolerance: int  # 1-10

def kelly_fraction(p: float, b: float) -> float:
    """Calculate Kelly Criterion fraction."""
    if b <= 0:
        return 0.0
    return max(0.0, (b * p - (1 - p)) / b)

def humanistic_adjustment(profile: Profile, kelly_frac: float) -> float:
    """Adjust Kelly fraction based on personal factors."""
    mult = 1.0
    
    # Age adjustment
    if profile.age < 18 or profile.age > 120:
        print("Error: Age must be between 18 and 120.")
        sys.exit(1)
    elif profile.age < 30:
        mult *= 1.05  # slightly more aggressive when younger
    elif profile.age < 45:
        mult *= 1.0  # baseline
    elif profile.age < 60:
        mult *= 0.9  # more conservative
    else:
        mult *= 0.8
    
    # Marital status
    if profile.marital_status.lower() in ("married", "partnered"):
        mult *= 0.85
    
    # Kids adjustment
    if profile.kids > 0:
        mult *= max(0.5, 1 - 0.07 - 0.03 * (profile.kids - 1))
    
    # Risk tolerance (1-10 → 0.5-1.4)
    rt_mult = 0.5 + (profile.risk_tolerance - 1) * (0.9 / 9)
    mult *= rt_mult
    
    adjusted = kelly_frac * mult
    
    # Cap by max % net worth (2%-20%)
    max_pct = min(max(0.05 + (profile.risk_tolerance - 5) * 0.015, 0.02), 0.2)
    if profile.net_worth <= 0:
        return 0.0
    implied_frac = (max_pct * profile.net_worth) / max(profile.bankroll, 1e-9)
    
    return min(adjusted, implied_frac, 0.5)

def validate_input(prompt: str, input_type: str, min_val=None, max_val=None, 
                   allowed_values=None) -> any:
    """Validate user input with comprehensive checks."""
    while True:
        try:
            value = input(prompt).strip()
            
            if input_type == "int":
                result = int(value)
            elif input_type == "float":
                result = float(value)
            elif input_type == "str":
                result = value.lower()
            else:
                result = value
            
            # Check min/max 
            if min_val is not None and result < min_val:
                print(f"Error: Value must be at least {min_val}. Please try again.")
                continue
            if max_val is not None and result > max_val:
                print(f"Error: Value must be at most {max_val}. Please try again.")
                continue
            
            # Check allowed values
            if allowed_values is not None and result not in allowed_values:
                print(f"Error: Value must be one of {allowed_values}. Please try again.")
                continue
            
            return result
            
        except ValueError:
            print(f"Error: Please enter a valid {input_type}. Try again.")
        except KeyboardInterrupt:
            print("\nExiting...")
            sys.exit(0)

def main():
    print("\n" * 4)
    print("=== Bet Size Calculator ===\n")
    
    age = validate_input("Enter your age: ", "int", min_val=18, max_val=120)
    
    bankroll = validate_input("Enter your available bankroll ($): ", "float", min_val=0)
    if bankroll == 0:
        print("Error: Bankroll must be greater than $0.")
        sys.exit(1)
    
    net_worth = validate_input("Enter your total net assets ($): ", "float", min_val=0)
    if net_worth < bankroll:
        print("Error: Net worth cannot be less than bankroll.")
        sys.exit(1)
    
    marital_status = validate_input(
        "Enter marital status (single/married/partnered): ", 
        "str",
        allowed_values=["single", "married", "partnered"]
    )
    
    kids = validate_input("Enter number of dependent children: ", "int", min_val=0, max_val=20)
    
    risk_tolerance = validate_input(
        "Enter risk tolerance (1=low, 10=high): ", 
        "int", 
        min_val=1, 
        max_val=10
    )
    
    profile = Profile(bankroll, net_worth, age, marital_status, kids, risk_tolerance)
    
    print()
    p = validate_input("Enter probability of winning (0-1): ", "float", min_val=0, max_val=1)
    if p == 0:
        print("\nError: Cannot bet with 0% probability of winning.")
        sys.exit(1)
    if p == 1:
        print("\nError: 100% probability is unrealistic. No bet is guaranteed.")
        sys.exit(1)
    
    b = validate_input("Enter net odds (e.g., 1 for even money, 9 for 9:1): ", "float", min_val=0.01)
    if b > 1000:
        print("\nError: Odds over 1000:1 are unrealistic.")
        sys.exit(1)
    
    # Calculate recommended bet sixe
    raw_k = kelly_fraction(p, b)
    final_fraction = humanistic_adjustment(profile, raw_k)
    bet_amount = final_fraction * bankroll
    
    print("\n--- Recommended Bet ---")
    print(f"You should bet: ${bet_amount:.2f}")
    
    # text output ahora
    if final_fraction <= 0:
        print("No positive edge detected or human risk factors require zero betting. "
              "Avoid wagering your bankroll in this situation.")
    else:
        print(f"This bet size is based on your edge ({p*100:.1f}% chance to win) and "
              f"adjusted for your personal factors like age, kids, and risk tolerance. "
              f"It balances growth potential with safety to protect your net assets.")

if __name__ == "__main__":
    main()
