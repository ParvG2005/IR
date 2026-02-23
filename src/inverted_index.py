import pickle
from pathlib import Path

def create_index():
    index = {}
    index['postings'] = {}
    index['doc_lengths'] = {}
    index['doc_map'] = {}
    index['vocab'] = set()
    return index

def add_document(index, doc_id, text, title, stopwords):
    index['doc_map'][doc_id] = title
    
    import src.preprocessing as preprocessing
    
    norm_text = preprocessing.norm(text)
    raw_tokens = preprocessing.tok(norm_text)
    
    tokens = []
    
    for token in raw_tokens:
        is_stop = token in stopwords
        
        if is_stop == True:
            continue
            
        stem_val = preprocessing.stem(token)
        tokens.append(stem_val)
    
    num_tokens = len(tokens)
    index['doc_lengths'][doc_id] = num_tokens
    
    for token in tokens:
        index['vocab'].add(token)
    
    term_pos = {}
    
    pos = 0
    for token in tokens:
        has_term = token in term_pos
        
        if has_term == False:
            term_pos[token] = [] 
        
        term_pos[token].append(pos)
        pos = pos + 1 
        
    for term in term_pos.keys():
        positions = term_pos[term]
        
        has_term = term in index['postings']
        if has_term == False:
            index['postings'][term] = []
        
        posting = (doc_id, positions)
        index['postings'][term].append(posting)

def get_postings(index, term):
    has_term = term in index['postings']
    
    if has_term == True:
        postings = index['postings'][term]
        return postings
        
    return []

def get_doc_freq(index, term):
    postings = get_postings(index, term)
    df = len(postings)
    return df

def save(index, dest):
    path = Path(dest)
    
    parent = path.parent
    has_parent = parent.exists()
    
    if has_parent == False:
        parent.mkdir(parents=True, exist_ok=True)
    
    data = {}
    clean_postings = {}
    for term in index['postings'].keys():
        clean_postings[term] = index['postings'][term]
        
    data['postings'] = clean_postings
    data['doc_lengths'] = index['doc_lengths']
    data['doc_map'] = index['doc_map']
    
    vocab_list = []
    for term in index['vocab']:
        vocab_list.append(term)
        
    data['vocab'] = vocab_list
    
    try:
        f = path.open('wb')
        pickle.dump(data, f)
        f.close()
        
        msg = "Index successfully saved to " + str(path)
        print(msg)
    except Exception as e:
        msg = "Error saving index: " + str(e)
        print(msg)


def load(src):
    path = Path(src)
    index = create_index()
    
    try:
        f = path.open('rb')
        data = pickle.load(f)
        f.close()
        
        has_postings = 'postings' in data
        if has_postings == True:
            index['postings'] = data['postings']
        else:
            index['postings'] = {}
            
        has_lens = 'doc_lengths' in data
        if has_lens == True:
            index['doc_lengths'] = data['doc_lengths']
        else:
            index['doc_lengths'] = {}
            
        has_map = 'doc_map' in data
        if has_map == True:
            index['doc_map'] = data['doc_map']
        else:
            index['doc_map'] = {}
            
        has_vocab = 'vocab' in data
        if has_vocab == True:
            vocab_list = data['vocab']
            index['vocab'] = set()
            for term in vocab_list:
                index['vocab'].add(term)
        else:
            index['vocab'] = set()
        
        num_terms = len(index['vocab'])
        msg = "Index loaded from " + str(path) + " with " + str(num_terms) + " terms."
        print(msg)
        
    except FileNotFoundError:
        msg = "Index file not found: " + str(path)
        print(msg)
    except Exception as e:
        msg = "Error loading index: " + str(e)
        print(msg)
        
    return index