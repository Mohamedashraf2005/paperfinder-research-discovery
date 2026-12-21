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
    "id": 0,
    "label": "Genomics & Proteomics",
    "top_words": ["gene", "protein", "sequence", "genome", "available", "database", "expression", "structure", "biological", "dna"],
    "paper_count": 3811,
    "paper_ids": []
  },
  {
    "id": 1,
    "label": "Speech & Audio Processing",
    "top_words": ["speech", "speaker", "recognition", "acoustic", "sound", "music", "audio", "signal", "feature", "noise"],
    "paper_count": 2651,
    "paper_ids": []
  },
  {
    "id": 2,
    "label": "Security, Privacy & Protocols",
    "top_words": ["security", "attack", "privacy", "protocol", "secure", "network", "key", "service", "authentication", "user"],
    "paper_count": 3805,
    "paper_ids": []
  },
  {
    "id": 3,
    "label": "Analog & RF Circuits",
    "top_words": ["cmos", "voltage", "power", "amplifier", "circuit", "frequency", "low", "noise", "current", "converter"],
    "paper_count": 1286,
    "paper_ids": []
  },
  {
    "id": 4,
    "label": "Face & Biometric Recognition",
    "top_words": ["face", "recognition", "image", "facial", "feature", "character", "video", "human", "biometric", "fingerprint"],
    "paper_count": 2023,
    "paper_ids": []
  },
  {
    "id": 5,
    "label": "Remote Sensing & SAR Imaging",
    "top_words": ["radar", "sar", "image", "surface", "band", "land", "satellite", "resolution", "soil", "hyperspectral"],
    "paper_count": 2219,
    "paper_ids": []
  },
  {
    "id": 6,
    "label": "Signal Filtering & Estimation",
    "top_words": ["filter", "signal", "estimation", "noise", "frequency", "error", "estimate", "matrix", "sensor", "linear"],
    "paper_count": 2462,
    "paper_ids": []
  },
  {
    "id": 7,
    "label": "Graph Theory & Quantum Math",
    "top_words": ["graph", "vertex", "equation", "quantum", "function", "polynomial", "number", "set", "solution", "bound"],
    "paper_count": 3665,
    "paper_ids": []
  },
  {
    "id": 8,
    "label": "Machine Learning & Clustering",
    "top_words": ["learning", "clustering", "classification", "classifier", "kernel", "feature", "class", "set", "cluster", "machine"],
    "paper_count": 2397,
    "paper_ids": []
  },
  {
    "id": 9,
    "label": "Multi-Agent Optimization & Games",
    "top_words": ["agent", "optimization", "decision", "game", "solution", "simulation", "cost", "optimal", "strategy", "market"],
    "paper_count": 5479,
    "paper_ids": []
  },
  {
    "id": 10,
    "label": "Fuzzy & Spiking Neural Nets",
    "top_words": ["fuzzy", "neural", "network", "neuron", "learning", "rule", "set", "function", "input", "spike"],
    "paper_count": 2354,
    "paper_ids": []
  },
  {
    "id": 11,
    "label": "Medical & Brain Imaging",
    "top_words": ["image", "brain", "segmentation", "imaging", "tissue", "registration", "signal", "patient", "mri", "analysis"],
    "paper_count": 2875,
    "paper_ids": []
  },
  {
    "id": 12,
    "label": "Video Coding & Watermarking",
    "top_words": ["coding", "image", "video", "compression", "motion", "bit", "block", "watermarking", "rate", "frame"],
    "paper_count": 2235,
    "paper_ids": []
  },
  {
    "id": 13,
    "label": "3D Vision & Object Tracking",
    "top_words": ["image", "camera", "object", "surface", "motion", "tracking", "shape", "point", "scene", "color"],
    "paper_count": 5410,
    "paper_ids": []
  },
  {
    "id": 14,
    "label": "Content-Based Retrieval & Vision",
    "top_words": ["image", "feature", "object", "retrieval", "segmentation", "video", "texture", "visual", "color", "detection"],
    "paper_count": 2329,
    "paper_ids": []
  },
  {
    "id": 15,
    "label": "Distributed, Grid & Cloud Systems",
    "top_words": ["peer", "service", "network", "resource", "grid", "server", "distributed", "cloud", "storage", "computing"],
    "paper_count": 3958,
    "paper_ids": []
  },
  {
    "id": 16,
    "label": "Information Retrieval & Web Search",
    "top_words": ["document", "web", "query", "text", "information", "user", "search", "language", "word", "semantic"],
    "paper_count": 4720,
    "paper_ids": []
  },
  {
    "id": 17,
    "label": "Network Traffic & Routing",
    "top_words": ["network", "traffic", "packet", "routing", "service", "tcp", "queue", "bandwidth", "delay", "path"],
    "paper_count": 2726,
    "paper_ids": []
  },
  {
    "id": 18,
    "label": "Educational Technology & E-Learning",
    "top_words": ["learning", "student", "course", "design", "user", "game", "computer", "education", "technology", "teaching"],
    "paper_count": 3801,
    "paper_ids": []
  },
  {
    "id": 19,
    "label": "VLSI Testing & Fault Diagnosis",
    "top_words": ["test", "fault", "circuit", "scan", "testing", "design", "bist", "pattern", "testability", "generation"],
    "paper_count": 1221,
    "paper_ids": []
  },
  {
    "id": 20,
    "label": "Knowledge Management & Social Info",
    "top_words": ["information", "knowledge", "user", "research", "technology", "social", "service", "management", "context", "business"],
    "paper_count": 3707,
    "paper_ids": []
  },
  {
    "id": 21,
    "label": "Digital Logic & Timing Design",
    "top_words": ["circuit", "power", "design", "gate", "delay", "chip", "logic", "clock", "cmos", "timing"],
    "paper_count": 2380,
    "paper_ids": []
  },
  {
    "id": 22,
    "label": "Computer Architecture & Memory",
    "top_words": ["processor", "memory", "cache", "hardware", "parallel", "architecture", "design", "instruction", "core", "chip"],
    "paper_count": 4328,
    "paper_ids": []
  },
  {
    "id": 23,
    "label": "Robotics & Manipulation",
    "top_words": ["robot", "control", "force", "motion", "manipulator", "task", "sensor", "human", "robotic", "planning"],
    "paper_count": 4461,
    "paper_ids": []
  },
  {
    "id": 24,
    "label": "Nonlinear & Fuzzy Control Systems",
    "top_words": ["control", "controller", "stability", "nonlinear", "linear", "converter", "fuzzy", "output", "state", "condition"],
    "paper_count": 2864,
    "paper_ids": []
  },
  {
    "id": 25,
    "label": "Program Analysis & Verification",
    "top_words": ["program", "language", "logic", "test", "testing", "specification", "software", "query", "analysis", "real"],
    "paper_count": 4815,
    "paper_ids": []
  },
  {
    "id": 26,
    "label": "Software Engineering & Workflows",
    "top_words": ["software", "service", "process", "development", "web", "business", "requirement", "project", "component", "design"],
    "paper_count": 4743,
    "paper_ids": []
  },
  {
    "id": 27,
    "label": "Wireless Sensor & Ad-Hoc Networks",
    "top_words": ["network", "wireless", "sensor", "node", "protocol", "energy", "routing", "packet", "mobile", "transmission"],
    "paper_count": 4918,
    "paper_ids": []
  },
  {
    "id": 28,
    "label": "Channel Coding & OFDM Receivers",
    "top_words": ["code", "channel", "decoding", "receiver", "ofdm", "error", "frequency", "signal", "symbol", "complexity"],
    "paper_count": 3175,
    "paper_ids": []
  },
  {
    "id": 29,
    "label": "MIMO, Relaying & Fading Channels",
    "top_words": ["channel", "relay", "antenna", "interference", "mimo", "fading", "scheme", "power", "user", "capacity"],
    "paper_count": 3174,
    "paper_ids": []
  }
];

const COMPARISON = {
  "query": "transformer summarization",
  "semantic": { "p_at_5": 0.8, "mrr": 0.92, "papers": [] },
  "tfidf": { "p_at_5": 0.4, "mrr": 0.51, "papers": [] },
  "bm25": { "p_at_5": 0.6, "mrr": 0.73, "papers": [] }
};
