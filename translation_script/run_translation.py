"""
task:
1. use LLM API to translate input monolingual subtitle of source language to bilingual subtitle of both source and target language
2. the timestamp of subtitle stays the same for output
3. use openrouter LLM API

input: monolingual subtitle .srt file
output: translated bilingual .srt file

example of openrouter API:
======================================
from openai import OpenAI

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key="<OPENROUTER_API_KEY>",
)

completion = client.chat.completions.create(
  extra_headers={
    "HTTP-Referer": "<YOUR_SITE_URL>", # Optional. Site URL for rankings on openrouter.ai.
    "X-Title": "<YOUR_SITE_NAME>", # Optional. Site title for rankings on openrouter.ai.
  },
  model="openai/gpt-4o",
  messages=[
    {
      "role": "user",
      "content": "What is the meaning of life?"
    }
  ]
)

print(completion.choices[0].message.content)
======================================

"""

import os
import sys
import json
import re
from openai import OpenAI


class SubtitleEntry:
    """Represents a single subtitle entry"""
    def __init__(self, index, timestamp, text):
        self.index = index
        self.timestamp = timestamp
        self.text = text
        self.refined_text = ""  # For v1 template
        self.translation = ""


def parse_srt_file(file_path):
    """Parse SRT file and return list of SubtitleEntry objects"""
    print(f"Parsing SRT file: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by double newlines to get individual subtitle blocks
    blocks = re.split(r'\n\s*\n', content.strip())

    subtitles = []
    for block in blocks:
        if not block.strip():
            continue

        lines = block.strip().split('\n')
        if len(lines) < 3:
            continue

        try:
            index = int(lines[0].strip())
            timestamp = lines[1].strip()
            text = '\n'.join(lines[2:])

            subtitles.append(SubtitleEntry(index, timestamp, text))
        except (ValueError, IndexError) as e:
            print(f"Warning: Skipping malformed subtitle block: {e}")
            continue

    print(f"Parsed {len(subtitles)} subtitle entries")
    return subtitles


def load_prompt_template(template_path):
    """Load and return prompt template"""
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def prepare_system_prompt(template, source_lang, target_lang, additional_context=""):
    """Replace variables in template to create system prompt"""
    prompt = template.replace("{{sourceLanguage}}", source_lang)
    prompt = prompt.replace("{{targetLanguage}}", target_lang)
    prompt = prompt.replace("{{additionalContext}}", additional_context)
    return prompt


def create_translation_request(subtitles, batch_start, batch_size):
    """Create user message for translation request"""
    batch_end = min(batch_start + batch_size, len(subtitles))

    current_batch = []
    for i in range(batch_start, batch_end):
        subtitle = subtitles[i]
        current_batch.append({
            "index": subtitle.index,
            "original_text": subtitle.text
        })

    # Add context from previous and next batches if available
    context = {
        "current_batch_subtitles": current_batch
    }

    # Add previous batch for context
    if batch_start > 0:
        prev_start = max(0, batch_start - batch_size)
        prev_batch = []
        for i in range(prev_start, batch_start):
            prev_batch.append({
                "index": subtitles[i].index,
                "original_text": subtitles[i].text
            })
        context["previous_batch_subtitles"] = prev_batch

    # Add next batch for context
    if batch_end < len(subtitles):
        next_end = min(len(subtitles), batch_end + batch_size)
        next_batch = []
        for i in range(batch_end, next_end):
            next_batch.append({
                "index": subtitles[i].index,
                "original_text": subtitles[i].text
            })
        context["next_batch_subtitles"] = next_batch

    return json.dumps(context, ensure_ascii=False, indent=2)


def extract_json_from_response(response_text):
    """Extract JSON from response that might be wrapped in markdown code blocks"""
    # Remove markdown code blocks if present
    if "```json" in response_text:
        # Extract content between ```json and ```
        start = response_text.find("```json") + 7
        end = response_text.find("```", start)
        response_text = response_text[start:end].strip()
    elif "```" in response_text:
        # Extract content between ``` and ```
        start = response_text.find("```") + 3
        end = response_text.find("```", start)
        response_text = response_text[start:end].strip()
    
    return response_text


def translate_batch(client, system_prompt, user_message, model):
    """Call LLM API to translate a batch of subtitles"""
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        response_text = completion.choices[0].message.content
        
        # Extract JSON from markdown code blocks if present
        clean_json = extract_json_from_response(response_text)
        
        result = json.loads(clean_json)
        return result.get("current_batch_subtitles_translation", [])
    
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print(f"Response text: {response_text[:500]}...")
        raise
    except Exception as e:
        print(f"Error during translation: {e}")
        raise


def save_bilingual_srt(subtitles, output_path, use_refined=False):
    """Save bilingual SRT file with original and translated text"""
    print(f"Saving bilingual subtitles to: {output_path}")

    with open(output_path, 'w', encoding='utf-8') as f:
        for subtitle in subtitles:
            f.write(f"{subtitle.index}\n")
            f.write(f"{subtitle.timestamp}\n")

            # Use refined text if available and requested
            if use_refined and subtitle.refined_text:
                f.write(f"{subtitle.refined_text}\n")
            else:
                f.write(f"{subtitle.text}\n")

            if subtitle.translation:
                f.write(f"{subtitle.translation}\n")
            f.write("\n")

    print(f"Successfully saved {len(subtitles)} bilingual subtitle entries")


def save_splited_bilingual_srt(subtitles, output_path, use_refined=False):
    """Save splited bilingual SRT file with source and target language in separate blocks"""
    print(f"Saving splited bilingual subtitles to: {output_path}")

    with open(output_path, 'w', encoding='utf-8') as f:
        index_counter = 1

        # First pass: Write all source language subtitles
        for subtitle in subtitles:
            f.write(f"{index_counter}\n")
            f.write(f"{subtitle.timestamp}\n")

            # Use refined text if available and requested
            if use_refined and subtitle.refined_text:
                f.write(f"{subtitle.refined_text}\n")
            else:
                f.write(f"{subtitle.text}\n")

            f.write("\n")
            index_counter += 1

        # Second pass: Write all target language subtitles
        for subtitle in subtitles:
            if subtitle.translation:
                f.write(f"{index_counter}\n")
                f.write(f"{subtitle.timestamp}\n")
                f.write(f"{subtitle.translation}\n")
                f.write("\n")
                index_counter += 1

    print(f"Successfully saved {index_counter - 1} splited subtitle entries")


def main():
    # Configuration
    API_KEY = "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"  # translation
    #MODEL = "tngtech/deepseek-r1t2-chimera:free"  # Can be changed to other models
    #MODEL = "google/gemini-2.5-flash"  # Can be changed to other models
    MODEL = "deepseek/deepseek-chat-v3-0324"  # Can be changed to other models
    SOURCE_LANGUAGE = "English"
    TARGET_LANGUAGE = "Chinese"
    ADDITIONAL_CONTEXT = ""
    BATCH_SIZE = 20  # Number of subtitles to translate per API call
    TEMPLATE_VERSION = "v1"  # "v0" or "v1"
    GENERATE_SPLITED = True  # Whether to generate splited bilingual SRT

    # Check API key
    if not API_KEY:
        print("Error: Please set your OpenRouter API key in the API_KEY variable")
        print("Get your API key from: https://openrouter.ai/keys")
        sys.exit(1)

    # Check input file
    if len(sys.argv) < 2:
        print("Usage: python run_translation.py <input_srt_file>")
        print("Example: python run_translation.py 1_1764488724.srt")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.exists(input_file):
        print(f"Error: File not found: {input_file}")
        sys.exit(1)

    # Output files
    base_name = os.path.splitext(input_file)[0]
    output_file = f"{base_name}_bilingual.srt"
    output_splited_file = f"{base_name}_splited_bilingual.srt"

    # Load prompt template
    if TEMPLATE_VERSION == "v1":
        template_filename = "translation_prompt.template.v1"
    elif TEMPLATE_VERSION == "v0":
        template_filename = "translation_prompt.template.v0"
    else:
        print(f"Error: Invalid template version: {TEMPLATE_VERSION}")
        sys.exit(1)

    template_path = os.path.join(os.path.dirname(__file__), template_filename)
    if not os.path.exists(template_path):
        print(f"Error: Template file not found: {template_path}")
        print(f"Looking for: {template_path}")
        sys.exit(1)

    print(f"Using template: {template_filename}")

    prompt_template = load_prompt_template(template_path)
    system_prompt = prepare_system_prompt(
        prompt_template,
        SOURCE_LANGUAGE,
        TARGET_LANGUAGE,
        ADDITIONAL_CONTEXT
    )

    # Parse input SRT file
    subtitles = parse_srt_file(input_file)

    if not subtitles:
        print("Error: No subtitles found in input file")
        sys.exit(1)

    # Initialize OpenAI client for OpenRouter
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY
    )

    # Translate subtitles in batches
    print(f"\nTranslating {len(subtitles)} subtitles in batches of {BATCH_SIZE}...")
    print(f"Model: {MODEL}")
    print(f"Source: {SOURCE_LANGUAGE} -> Target: {TARGET_LANGUAGE}\n")

    total_batches = (len(subtitles) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_num in range(total_batches):
        batch_start = batch_num * BATCH_SIZE
        batch_end = min(batch_start + BATCH_SIZE, len(subtitles))

        print(f"Processing batch {batch_num + 1}/{total_batches} (entries {batch_start + 1}-{batch_end})...")

        # Create translation request
        user_message = create_translation_request(subtitles, batch_start, BATCH_SIZE)

        # Call API
        translations = translate_batch(client, system_prompt, user_message, MODEL)

        # Update subtitles with translations and refined text (if v1)
        translated_indices = set()
        for trans in translations:
            index = trans.get("index")
            translation_text = trans.get("translation", "")
            refined_text = trans.get("refined_original_text", "")
            
            # Find subtitle by index and update
            for subtitle in subtitles:
                if subtitle.index == index:
                    subtitle.translation = translation_text
                    if refined_text:  # v1 template provides refined text
                        subtitle.refined_text = refined_text
                    translated_indices.add(index)
                    break
        
        # Verify all subtitles in this batch were translated
        expected_indices = set(range(batch_start + 1, batch_end + 1))
        missing_indices = expected_indices - translated_indices
        if missing_indices:
            print(f"WARNING: Missing translations for subtitle indices: {sorted(missing_indices)}")
            print(f"Expected {len(expected_indices)} translations, got {len(translated_indices)}")
        
        print(f"Batch {batch_num + 1} completed ({len(translated_indices)}/{batch_end - batch_start} translated).")

    # Determine if we should use refined text (v1 template)
    use_refined = TEMPLATE_VERSION == "v1"

    # Save bilingual SRT
    save_bilingual_srt(subtitles, output_file, use_refined=use_refined)

    # Save splited bilingual SRT if requested
    if GENERATE_SPLITED:
        save_splited_bilingual_srt(subtitles, output_splited_file, use_refined=use_refined)

    print("\n" + "="*50)
    print("Translation complete!")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    if GENERATE_SPLITED:
        print(f"Splited Output: {output_splited_file}")
    print(f"Template: {template_filename}")
    print(f"Language: {SOURCE_LANGUAGE} -> {TARGET_LANGUAGE}")
    print("="*50)


if __name__ == "__main__":
    main()
