// mock.js - FAKE DATA, DO NOT CHANGE SHAPE
const PAPERS = [
  {
    "id": "1",
    "title": "BERT: Pre-training of Deep Bidirectional Transformers",
    "authors": ["Jacob Devlin", "Ming-Wei Chang"],
    "year": 2019,
    "venue": "NAACL",
    "citations": 14203,
    "abstract": "We introduce a new language representation model that captures bidirectional context from unlabeled text across multiple downstream natural language processing tasks.",
    "cluster_id": 4,
    "similar_ids": ["2", "3", "4", "5"]
  },
  {
    "id": "2",
    "title": "Attention Is All You Need",
    "authors": ["Ashish Vaswani", "Noam Shazeer"],
    "year": 2017,
    "venue": "NeurIPS",
    "citations": 98500,
    "abstract": "We propose a network architecture based solely on attention mechanisms, dispensing with recurrence and convolutions for sequence transduction tasks.",
    "cluster_id": 4,
    "similar_ids": ["1", "3", "4", "5"]
  },
  {
    "id": "3",
    "title": "BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation",
    "authors": ["Mike Lewis", "Yinhan Liu"],
    "year": 2020,
    "venue": "ACL",
    "citations": 8740,
    "abstract": "We present BART, a denoising autoencoder for pretraining sequence-to-sequence models that is particularly effective for abstractive text summarization.",
    "cluster_id": 1,
    "similar_ids": ["1", "2", "4", "5"]
  },
  {
    "id": "4",
    "title": "RoBERTa: A Robustly Optimized BERT Pretraining Approach",
    "authors": ["Yinhan Liu", "Myle Ott"],
    "year": 2019,
    "venue": "ACL",
    "citations": 19320,
    "abstract": "We present a replication study of BERT pretraining that carefully measures the impact of training data size, batch size, and dynamic masking.",
    "cluster_id": 4,
    "similar_ids": ["1", "2", "3", "5"]
  },
  {
    "id": "5",
    "title": "PEGASUS: Pre-training with Extracted Gap-sentences for Abstractive Summarization",
    "authors": ["Jingqing Zhang", "Yao Zhao"],
    "year": 2020,
    "venue": "EMNLP",
    "citations": 4120,
    "abstract": "We propose pre-training large Transformer-based encoder-decoder models with gap-sentence generation for strong abstractive summarization performance.",
    "cluster_id": 1,
    "similar_ids": ["1", "2", "3", "4"]
  }
];

const CLUSTERS = [
  {
    "id": 1,
    "label": "Summarization",
    "top_words": ["summarization", "bart", "pegasus", "abstractive"],
    "paper_count": 215,
    "paper_ids": ["3", "5"]
  },
  {
    "id": 4,
    "label": "Transformers & Pretraining",
    "top_words": ["bert", "attention", "transformer", "pretrain"],
    "paper_count": 312,
    "paper_ids": ["1", "2", "4"]
  }
];

const COMPARISON = {
  "query": "transformer summarization",
  "semantic": { "p_at_5": 0.8, "mrr": 0.92, "papers": [] },
  "tfidf": { "p_at_5": 0.4, "mrr": 0.51, "papers": [] },
  "bm25": { "p_at_5": 0.6, "mrr": 0.73, "papers": [] }
};
