import re

def parse_answer_key(text):
    answer_key = {}
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line_stripped = line.strip()
        # Skip lines that are just separators or section headers
        if line_stripped and not line_stripped.startswith('===') and not line_stripped.startswith('---'):
            # Skip lines with "SECTION" or "Each question"
            if 'SECTION' not in line_stripped.upper() and 'Each question' not in line_stripped:
                cleaned_lines.append(line)
    
    text = '\n'.join(cleaned_lines)
    
    # ============================================
    # EXTRACT QUESTION-ANSWER PAIRS
    # ============================================
    
    pattern = re.compile(
        r"Question\s+([A-Z]?\d+)\s*:?\s*(.*?)(?=Question\s+[A-Z]?\d+\s*:|$)",
        re.DOTALL | re.IGNORECASE
    )
    
    matches = pattern.findall(text)
    
    for question_no, content in matches:
        content = content.strip()
        
        # Remove "Answer:" label if present
        if 'Answer:' in content:
            parts = content.split('Answer:', 1)
            answer_text = parts[1].strip() if len(parts) > 1 else content
        else:
            answer_text = content
        
        # Clean answer text - remove extra spaces, newlines
        if answer_text:
            answer_text = ' '.join(answer_text.split())
        
        if question_no and answer_text:
            answer_key[question_no] = answer_text
    
    return answer_key