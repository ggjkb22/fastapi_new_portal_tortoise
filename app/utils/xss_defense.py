## XSS防御

def xss_defense(value: str) -> bool:
    key_words = ['<script>','</script>']
    tem_value = value.lower()
    for key_word in key_words:
        if key_word in tem_value:
            return False
    return True
    
