import json
import glob
import random

SEEN_BET_TYPES = ['seen_bet', 'seen_bot']

def shuffle_question_options(question):
    """
    Shuffles the options of a seen_bet question and updates correct_answer index.
    Returns True if the question was modified.
    """
    options = question.get('options', [])
    correct_idx = question.get('correct_answer')

    if correct_idx is None or not isinstance(options, list) or len(options) < 2:
        return False

    if correct_idx >= len(options):
        return False

    correct_option = options[correct_idx]

    # Build list of (option_text, is_correct)
    indexed_options = [(opt, i == correct_idx) for i, opt in enumerate(options)]

    # Shuffle until the correct answer lands in a DIFFERENT position
    # (to guarantee actual randomization, not just a no-op)
    max_attempts = 20
    for _ in range(max_attempts):
        random.shuffle(indexed_options)
        new_correct_idx = next(i for i, (_, is_correct) in enumerate(indexed_options) if is_correct)
        if new_correct_idx != correct_idx:
            break

    question['options'] = [opt for opt, _ in indexed_options]
    question['correct_answer'] = new_correct_idx
    return True


def process_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"  [SKIP] Could not read {file_path}: {e}")
        return 0

    if not isinstance(data, dict) or 'questions' not in data:
        return 0

    shuffled_count = 0
    for i, question in enumerate(data['questions']):
        if question.get('type') in SEEN_BET_TYPES:
            modified = shuffle_question_options(question)
            if modified:
                shuffled_count += 1

    if shuffled_count > 0:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  Shuffled {shuffled_count} questions in: {file_path}")

    return shuffled_count


def main():
    print("=" * 55)
    print("  seen_bet Answer Randomizer")
    print("=" * 55)

    json_files = glob.glob('**/*.json', recursive=True)

    if not json_files:
        print("No JSON files found.")
        return

    total_shuffled = 0
    total_files = 0

    for file_path in sorted(json_files):
        count = process_file(file_path)
        if count > 0:
            total_files += 1
            total_shuffled += count

    print()
    print(f"Done! {total_shuffled} questions shuffled across {total_files} file(s).")
    print("=" * 55)


if __name__ == '__main__':
    main()
