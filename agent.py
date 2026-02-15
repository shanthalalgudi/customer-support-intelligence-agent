"""
Customer Support Intelligence Agent
Analyzes support tickets and provides triage, routing, and response suggestions
"""

import anthropic
import os
import sys
from pathlib import Path
from datetime import datetime

# Fix for Windows Unicode encoding issues
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Initialize Anthropic client
client = anthropic.Anthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY")
)

def read_tickets(filepath):
    """Read support tickets from file"""
    return Path(filepath).read_text()

def analyze_ticket(ticket_content):
    """Analyze a single support ticket"""
    
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": f"""Analyze this customer support ticket and provide:

1. CATEGORY: (Account/Billing/Technical/Feature Request/Security/Feedback)
2. URGENCY: (Critical/High/Medium/Low)
3. SENTIMENT: (Angry/Frustrated/Neutral/Happy)
4. CAN_AUTO_RESOLVE: (Yes/No)
5. ROUTING: Which team should handle this (Support/Billing/Engineering/Security)
6. SUGGESTED_RESPONSE: Draft response (if auto-resolvable) or key points to address

Ticket:
{ticket_content}

Provide analysis in a clear, structured format."""
            }
        ]
    )
    
    return message.content[0].text

def process_tickets(tickets_text):
    """Process all tickets and generate analysis"""
    
    # Split tickets by separator
    tickets = tickets_text.split('\n---\n')
    
    print(f"\n{'='*70}")
    print(f"Processing {len(tickets)} support tickets...")
    print(f"{'='*70}\n")
    
    results = []
    
    for i, ticket in enumerate(tickets, 1):
        if ticket.strip():
            # Extract ticket ID from first line
            first_line = ticket.split('\n')[0]
            ticket_id = first_line.split('|')[0].strip() if '|' in first_line else f"TICKET-{i:03d}"
            
            print(f"[{i}/{len(tickets)}] Analyzing {ticket_id}...")
            
            analysis = analyze_ticket(ticket)
            
            results.append({
                'ticket_id': ticket_id,
                'original': ticket,
                'analysis': analysis
            })
            
            print(f"✓ Complete\n")
    
    return results

def generate_summary_report(results):
    """Generate executive summary of ticket analysis"""
    
    all_analyses = "\n\n".join([
        f"Ticket: {r['ticket_id']}\n{r['analysis']}" 
        for r in results
    ])
    
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[
            {
                "role": "user",
                "content": f"""Based on these ticket analyses, create an executive summary with STRUCTURED METRICS FIRST.

{all_analyses}

Format your response EXACTLY like this:

# EXECUTIVE SUMMARY

## 📊 KEY METRICS AT A GLANCE

**Total Tickets:** [number]
**Auto-Resolvable:** [number] ([percentage]%)
**Require Human:** [number] ([percentage]%)

**By Urgency:**
- Critical: [number] ([percentage]%)
- High: [number] ([percentage]%)
- Medium: [number] ([percentage]%)
- Low: [number] ([percentage]%)

**By Category:**
- [Category]: [number]
- [Category]: [number]
- etc.

**By Sentiment:**
- Angry/Frustrated: [number]
- Neutral: [number]
- Happy: [number]

---

## 🚨 CRITICAL ISSUES (Immediate Action Required)

[List critical tickets with ticket IDs]

---

## 💡 KEY INSIGHTS & PATTERNS

[Common themes, trends, notable observations]

---

## ✅ RECOMMENDED ACTIONS

**Immediate (Today):**
- [Action 1]
- [Action 2]

**Short-term (This Week):**
- [Action 1]

**Process Improvements:**
- [Suggestion 1]

Keep it scannable with clear structure and numbers."""
            }
        ]
    )
    
    return message.content[0].text

def save_results(results, summary):
    """Save analysis results to files"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save detailed analysis
    detailed_output = []
    for result in results:
        detailed_output.append(f"{'='*70}")
        detailed_output.append(f"TICKET: {result['ticket_id']}")
        detailed_output.append(f"{'='*70}")
        detailed_output.append(result['original'])
        detailed_output.append(f"\n--- ANALYSIS ---")
        detailed_output.append(result['analysis'])
        detailed_output.append("\n")
    
    detailed_file = f"ticket_analysis_{timestamp}.txt"
    Path(detailed_file).write_text('\n'.join(detailed_output), encoding='utf-8')
    print(f"✓ Detailed analysis saved: {detailed_file}")
    
    # Save summary report
    summary_file = f"executive_summary_{timestamp}.md"
    Path(summary_file).write_text(summary, encoding='utf-8')
    print(f"✓ Executive summary saved: {summary_file}")
    
    return detailed_file, summary_file
    print(f"✓ Executive summary saved: {summary_file}")
    
    return detailed_file, summary_file

def main():
    print("\n" + "="*70)
    print("Customer Support Intelligence Agent")
    print("="*70)
    
    # Read tickets
    tickets_file = "sample_data/support_tickets.txt"
    
    if not Path(tickets_file).exists():
        print(f"\n❌ Error: {tickets_file} not found")
        print("   Please ensure sample tickets file exists")
        return
    
    print(f"\n📂 Reading tickets from {tickets_file}...")
    tickets_text = read_tickets(tickets_file)
    
    # Process tickets
    results = process_tickets(tickets_text)
    
    # Generate summary
    print(f"\n📊 Generating executive summary...")
    summary = generate_summary_report(results)
    
    # Save results
    print(f"\n💾 Saving results...")
    detailed_file, summary_file = save_results(results, summary)
    
    # Display summary
    print("\n" + "="*70)
    print("EXECUTIVE SUMMARY")
    print("="*70)
    print(summary)
    
    print("\n" + "="*70)
    print("✨ Analysis Complete!")
    print("="*70)
    print(f"\nGenerated files:")
    print(f"  • {detailed_file} - Detailed ticket analysis")
    print(f"  • {summary_file} - Executive summary")
    print()

if __name__ == "__main__":
    main()
