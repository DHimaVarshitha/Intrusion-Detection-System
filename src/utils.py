
import datetime
import os

def get_precautions(attack_type):
    """Returns detailed recovery precautions based on the attack type."""
    precautions = {
        'Benign': "Traffic is normal. No action required.",
        'DoS': "1. Immediate Action: Block the offending source IP at the firewall.\n2. Mitigation: Enable rate limiting and filtering for suspicious packets.\n3. Analysis: Inspect traffic logs for specific signature patterns to refine firewall rules.",
        'DDoS': "1. Priority: Activate upstream DDoS protection (e.g., Cloudflare, Akamai, or AWS Shield).\n2. Infrastructure: Scale resources horizontally to handle increased load.\n3. Defensive: Implement geo-blocking or sinkholing for known malicious subnets.",
        'Bot': "1. Access Control: Enable CAPTCHA or 'Under Attack' mode on all public forms.\n2. Filtering: Block requests matching known malicious Bot user-agents.\n3. Monitoring: Flag and throttle accounts with abnormally high interaction frequencies."
    }
    return precautions.get(attack_type, "Action Required: Contact your security response team immediately.")

def get_severity(attack_type):
    """Returns severity level."""
    severity = {
        'Benign': 'Normal',
        'DoS': 'High',
        'DDoS': 'Critical',
        'Bot': 'Medium'
    }
    return severity.get(attack_type, 'Unknown')

def log_alert(attack_type, confidence, filename):
    """Generates an alert log with absolute pathing."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] ALERT: {attack_type} detected in '{filename}' | Confidence: {confidence:.2f}% | Severity: {get_severity(attack_type)}\n"
    
    # Use absolute path to avoid confusion between different projects
    log_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "alerts.log")
    with open(log_path, "a", encoding='utf-8') as f:
        f.write(log_entry)
