"""Descriptive tokenizer check (CPU, tokenizer only; no model, no confirmation data). transformers warns that rendering the chat template
to text and encoding it (dlib.DEngine.prompt / ids, add_special_tokens=False) is unsafe for MistralCommonBackend. For every entered DO model:
the ids the DO pipeline used versus the template tokenized directly (apply_chat_template(tokenize=True)), on one dev prompt; whether the
control tokens (BOS, [INST], [/INST], <start_of_turn>, ...) came out as single special ids. Output: results/tokcheck15.json."""
from lib15 import *
from transformers import AutoTokenizer
import dlib


def main():
    require_slurm(); out = {}
    for m in ('mistral_small', 'gemma3_12b', 'gemma', 'qwen3_32b'):
        cfg = DMODELS15[m]; tok = AutoTokenizer.from_pretrained(cfg['path'], local_files_only=True)
        if tok.chat_template is None and (Path(cfg['path']) / 'chat_template.json').exists():
            tok.chat_template = json.loads((Path(cfg['path']) / 'chat_template.json').read_text())['chat_template']
        msg = [dict(role='user', content=dlib.PROMPT.format('Today is Monday.'))]
        text = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        used = tok(text, add_special_tokens=False)['input_ids']
        direct = tok.apply_chat_template(msg, tokenize=True, add_generation_prompt=True)
        direct = direct['input_ids'] if isinstance(direct, dict) or hasattr(direct, 'keys') else direct
        direct = [int(x) for x in (direct[0] if direct and isinstance(direct[0], list) else direct)]
        out[m] = dict(tokenizer_class=type(tok).__name__, text=text, used_ids=[int(x) for x in used], direct_ids=direct, identical=[int(x) for x in used] == direct,
                      used_tokens=tok.convert_ids_to_tokens(used), direct_tokens=tok.convert_ids_to_tokens(direct), special_ids=sorted({int(x) for x in getattr(tok, 'all_special_ids', [])}))
        print('tokcheck15', m, type(tok).__name__, 'identical', out[m]['identical'], 'used', out[m]['used_tokens'][:8], 'direct', out[m]['direct_tokens'][:8], flush=True)
    dump(ROOT / 'results/tokcheck15.json', out)


if __name__ == '__main__':
    main()
