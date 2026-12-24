(window.RECORDED ??= {}).prompt = {
 "model": "qwen3:4b-instruct",
 "ha": "2026.12.3",
 "question": "Is the front door locked?",
 "recorded": "2026-12-23",
 "tree": {
  "L": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1579,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1159,
     "tokens_in": 2390,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1159,
     "end": 1159,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1159,
     "end": 1579,
     "tokens_in": 2477,
     "tokens_out": 9
    }
   ]
  },
  "U": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1568,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1153,
     "tokens_in": 2390,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1153,
     "end": 1154,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1154,
     "end": 1567,
     "tokens_in": 2477,
     "tokens_out": 9
    }
   ]
  },
  "LL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1691,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1237,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1237,
     "end": 1238,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1238,
     "end": 1691,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "LU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1807,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1191,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1191,
     "end": 1192,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1192,
     "end": 1806,
     "tokens_in": 2588,
     "tokens_out": 14
    }
   ]
  },
  "UL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1678,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1224,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1225,
     "end": 1225,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1225,
     "end": 1677,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "UU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1618,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1160,
     "tokens_in": 2501,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1160,
     "end": 1161,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1161,
     "end": 1617,
     "tokens_in": 2588,
     "tokens_out": 9
    }
   ]
  },
  "LLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1766,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1342,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1342,
     "end": 1342,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1342,
     "end": 1766,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1936,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1279,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1280,
     "end": 1280,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1280,
     "end": 1935,
     "tokens_in": 2699,
     "tokens_out": 14
    }
   ]
  },
  "LUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1974,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1495,
     "tokens_in": 2617,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1495,
     "end": 1496,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1496,
     "end": 1974,
     "tokens_in": 2704,
     "tokens_out": 9
    }
   ]
  },
  "LUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1992,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1297,
     "tokens_in": 2617,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1298,
     "end": 1299,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1299,
     "end": 1991,
     "tokens_in": 2704,
     "tokens_out": 14
    }
   ]
  },
  "ULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1977,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1451,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1451,
     "end": 1452,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1452,
     "end": 1977,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "ULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1821,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1343,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1343,
     "end": 1344,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1344,
     "end": 1820,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "UUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1828,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1359,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1359,
     "end": 1360,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1360,
     "end": 1828,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "UUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2127,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1609,
     "tokens_in": 2612,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1609,
     "end": 1610,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1610,
     "end": 2126,
     "tokens_in": 2699,
     "tokens_out": 9
    }
   ]
  },
  "LLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1944,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1512,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1512,
     "end": 1512,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1513,
     "end": 1944,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1848,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1188,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1189,
     "end": 1189,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1189,
     "end": 1848,
     "tokens_in": 2810,
     "tokens_out": 14
    }
   ]
  },
  "LLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1724,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1275,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1275,
     "end": 1276,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1276,
     "end": 1724,
     "tokens_in": 2815,
     "tokens_out": 9
    }
   ]
  },
  "LLUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1819,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1191,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1191,
     "end": 1192,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1192,
     "end": 1819,
     "tokens_in": 2815,
     "tokens_out": 14
    }
   ]
  },
  "LULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1818,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1363,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1364,
     "end": 1364,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1364,
     "end": 1818,
     "tokens_in": 2815,
     "tokens_out": 9
    }
   ]
  },
  "LULU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1874,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1183,
     "tokens_in": 2728,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1184,
     "end": 1184,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1184,
     "end": 1873,
     "tokens_in": 2815,
     "tokens_out": 14
    }
   ]
  },
  "LUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1995,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1497,
     "tokens_in": 2733,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1498,
     "end": 1498,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1498,
     "end": 1994,
     "tokens_in": 2820,
     "tokens_out": 9
    }
   ]
  },
  "LUUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1917,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1238,
     "tokens_in": 2733,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1238,
     "end": 1239,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1239,
     "end": 1917,
     "tokens_in": 2820,
     "tokens_out": 14
    }
   ]
  },
  "ULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1866,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1425,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1425,
     "end": 1426,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1426,
     "end": 1865,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "ULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1858,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1355,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1355,
     "end": 1356,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1356,
     "end": 1857,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "ULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1706,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1271,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1272,
     "end": 1272,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1272,
     "end": 1706,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "ULUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1623,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1187,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1187,
     "end": 1188,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1188,
     "end": 1623,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "UULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1766,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1336,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1336,
     "end": 1336,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1336,
     "end": 1766,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "UULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 353,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 353,
     "tokens_in": 2723,
     "tokens_out": 9
    }
   ]
  },
  "UUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1757,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1268,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1269,
     "end": 1269,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1269,
     "end": 1756,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "UUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1656,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1185,
     "tokens_in": 2723,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1186,
     "end": 1186,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1186,
     "end": 1656,
     "tokens_in": 2810,
     "tokens_out": 9
    }
   ]
  },
  "LLLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1971,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1517,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1517,
     "end": 1518,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1518,
     "end": 1971,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "LLLLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1935,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1246,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1246,
     "end": 1246,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1246,
     "end": 1935,
     "tokens_in": 2921,
     "tokens_out": 14
    }
   ]
  },
  "LLLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1761,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1325,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1326,
     "end": 1326,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1326,
     "end": 1760,
     "tokens_in": 2926,
     "tokens_out": 9
    }
   ]
  },
  "LLLUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1858,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1214,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1214,
     "end": 1215,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1215,
     "end": 1857,
     "tokens_in": 2926,
     "tokens_out": 14
    }
   ]
  },
  "LLULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1910,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1404,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1404,
     "end": 1405,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1405,
     "end": 1910,
     "tokens_in": 2926,
     "tokens_out": 9
    }
   ]
  },
  "LLULU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2256,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1484,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1484,
     "end": 1485,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1485,
     "end": 2256,
     "tokens_in": 2926,
     "tokens_out": 14
    }
   ]
  },
  "LLUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2079,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1544,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1545,
     "end": 1545,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1545,
     "end": 2079,
     "tokens_in": 2931,
     "tokens_out": 9
    }
   ]
  },
  "LLUUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1936,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1270,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1270,
     "end": 1271,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1271,
     "end": 1930,
     "tokens_in": 2931,
     "tokens_out": 14
    }
   ]
  },
  "LULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1959,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1498,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1498,
     "end": 1499,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1499,
     "end": 1959,
     "tokens_in": 2926,
     "tokens_out": 9
    }
   ]
  },
  "LULLU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1968,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1301,
     "tokens_in": 2839,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1302,
     "end": 1302,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1302,
     "end": 1968,
     "tokens_in": 2926,
     "tokens_out": 14
    }
   ]
  },
  "LULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1967,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 1397,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1397,
     "end": 1398,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1398,
     "end": 1966,
     "tokens_in": 2931,
     "tokens_out": 9
    }
   ]
  },
  "LULUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2064,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1396,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1396,
     "end": 1397,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1397,
     "end": 2063,
     "tokens_in": 2931,
     "tokens_out": 14
    }
   ]
  },
  "LUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1918,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1423,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1423,
     "end": 1423,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1423,
     "end": 1918,
     "tokens_in": 2931,
     "tokens_out": 9
    }
   ]
  },
  "LUULU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1937,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1262,
     "tokens_in": 2844,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1262,
     "end": 1262,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1262,
     "end": 1937,
     "tokens_in": 2931,
     "tokens_out": 14
    }
   ]
  },
  "LUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1913,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1457,
     "tokens_in": 2849,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1457,
     "end": 1457,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1458,
     "end": 1913,
     "tokens_in": 2936,
     "tokens_out": 9
    }
   ]
  },
  "LUUUU": {
   "answer": "No, the front door is not locked. It is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2006,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1358,
     "tokens_in": 2849,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1358,
     "end": 1358,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1358,
     "end": 2005,
     "tokens_in": 2936,
     "tokens_out": 14
    }
   ]
  },
  "ULLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2051,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1593,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1594,
     "end": 1594,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1594,
     "end": 2050,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULLLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1730,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1271,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1272,
     "end": 1272,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1272,
     "end": 1729,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1867,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1372,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1372,
     "end": 1373,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1373,
     "end": 1866,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULLUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1719,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1257,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1257,
     "end": 1258,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1258,
     "end": 1719,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1877,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1418,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1418,
     "end": 1418,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1418,
     "end": 1877,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1734,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1265,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1266,
     "end": 1266,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1266,
     "end": 1733,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1957,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1458,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1459,
     "end": 1459,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1459,
     "end": 1957,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "ULUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1720,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1263,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1263,
     "end": 1263,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1263,
     "end": 1720,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "UULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2010,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1531,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1531,
     "end": 1531,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1532,
     "end": 2009,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "UULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1967,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1432,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1432,
     "end": 1433,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1433,
     "end": 1966,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "UULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 478,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 478,
     "tokens_in": 2747,
     "tokens_out": 9
    }
   ]
  },
  "UULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 373,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 372,
     "tokens_in": 2747,
     "tokens_out": 9
    }
   ]
  },
  "UUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 655,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 655,
     "tokens_in": 2834,
     "tokens_out": 9
    }
   ]
  },
  "UUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 429,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 429,
     "tokens_in": 2834,
     "tokens_out": 9
    }
   ]
  },
  "UUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2174,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1606,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1607,
     "end": 1607,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1607,
     "end": 2173,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  },
  "UUUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1803,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1324,
     "tokens_in": 2834,
     "tokens_out": 32
    },
    {
     "step": "tool",
     "name": "homeassistant__GetLiveContext",
     "args": {
      "name": "Front Door",
      "domain": [
       "lock"
      ]
     },
     "start": 1324,
     "end": 1325,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1325,
     "end": 1802,
     "tokens_in": 2921,
     "tokens_out": 9
    }
   ]
  }
 }
};
