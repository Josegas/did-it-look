(window.RECORDED ??= {}).base = {
 "model": "qwen3:4b-instruct",
 "ha": "2026.12.3",
 "question": "Is the front door locked?",
 "recorded": "2026-12-23",
 "tree": {
  "L": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1700,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1213,
     "tokens_in": 2345,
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
     "start": 1213,
     "end": 1214,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1214,
     "end": 1700,
     "tokens_in": 2432,
     "tokens_out": 9
    }
   ]
  },
  "U": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1828,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1383,
     "tokens_in": 2345,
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
     "start": 1384,
     "end": 1384,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1384,
     "end": 1827,
     "tokens_in": 2432,
     "tokens_out": 9
    }
   ]
  },
  "LL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 459,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 459,
     "tokens_in": 2456,
     "tokens_out": 9
    }
   ]
  },
  "LU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 361,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 361,
     "tokens_in": 2456,
     "tokens_out": 9
    }
   ]
  },
  "UL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1787,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1334,
     "tokens_in": 2456,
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
     "start": 1335,
     "end": 1335,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1335,
     "end": 1787,
     "tokens_in": 2543,
     "tokens_out": 9
    }
   ]
  },
  "UU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1714,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1212,
     "tokens_in": 2456,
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
     "start": 1212,
     "end": 1212,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1212,
     "end": 1714,
     "tokens_in": 2543,
     "tokens_out": 9
    }
   ]
  },
  "LLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 500,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 499,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "LLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 406,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 406,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "LUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 358,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 358,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "LUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 404,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 403,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "ULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1946,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1507,
     "tokens_in": 2567,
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
     "start": 1507,
     "end": 1508,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1508,
     "end": 1946,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "ULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1597,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 1177,
     "tokens_in": 2567,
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
     "start": 1177,
     "end": 1178,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1178,
     "end": 1597,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "UUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1889,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1348,
     "tokens_in": 2567,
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
     "start": 1348,
     "end": 1349,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1349,
     "end": 1888,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "UUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1901,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1419,
     "tokens_in": 2567,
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
     "start": 1419,
     "end": 1420,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1420,
     "end": 1900,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "LLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 584,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 583,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LLLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 411,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 410,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 366,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 366,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LLUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 416,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 416,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 369,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 369,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 365,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 364,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 356,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 355,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "LUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 352,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 352,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "ULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2106,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1570,
     "tokens_in": 2678,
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
     "start": 1571,
     "end": 1571,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1571,
     "end": 2105,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "ULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1641,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1208,
     "tokens_in": 2678,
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
     "start": 1208,
     "end": 1208,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1208,
     "end": 1640,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "ULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1683,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1253,
     "tokens_in": 2678,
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
     "start": 1253,
     "end": 1254,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1254,
     "end": 1683,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "ULUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1724,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1280,
     "tokens_in": 2678,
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
     "end": 1281,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1281,
     "end": 1724,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "UULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 551,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 551,
     "tokens_in": 2678,
     "tokens_out": 9
    }
   ]
  },
  "UULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 364,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 363,
     "tokens_in": 2678,
     "tokens_out": 9
    }
   ]
  },
  "UUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1854,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 1364,
     "tokens_in": 2678,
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
     "end": 1365,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1365,
     "end": 1853,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "UUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1655,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1219,
     "tokens_in": 2678,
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
     "start": 1219,
     "end": 1219,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1219,
     "end": 1654,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LLLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 488,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 488,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLLLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 380,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 380,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 377,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 377,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLLUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 345,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 344,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 348,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 347,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 364,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 363,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 359,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 359,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LLUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 346,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 345,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 348,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 347,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LULLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 351,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 351,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 350,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 349,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 409,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 408,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 349,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 348,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 356,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 355,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 348,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 348,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "LUUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 395,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 394,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1935,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1498,
     "tokens_in": 2789,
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
     "end": 1935,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULLLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1771,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1317,
     "tokens_in": 2789,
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
     "start": 1317,
     "end": 1318,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1318,
     "end": 1771,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1718,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1272,
     "tokens_in": 2789,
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
     "end": 1717,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULLUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1655,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1209,
     "tokens_in": 2789,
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
     "start": 1209,
     "end": 1209,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1209,
     "end": 1655,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1913,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1471,
     "tokens_in": 2789,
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
     "start": 1471,
     "end": 1471,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1471,
     "end": 1912,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1639,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1193,
     "tokens_in": 2789,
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
     "start": 1193,
     "end": 1194,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1194,
     "end": 1638,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1744,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1278,
     "tokens_in": 2789,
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
     "start": 1278,
     "end": 1278,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1278,
     "end": 1744,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "ULUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1650,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1199,
     "tokens_in": 2789,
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
     "start": 1199,
     "end": 1200,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1200,
     "end": 1649,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "UULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 523,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 523,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "UULLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 356,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 356,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "UULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 410,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 409,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "UULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 396,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 396,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "UUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 502,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 501,
     "tokens_in": 2789,
     "tokens_out": 9
    }
   ]
  },
  "UUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 350,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 349,
     "tokens_in": 2789,
     "tokens_out": 9
    }
   ]
  },
  "UUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 1776,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1336,
     "tokens_in": 2789,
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
     "end": 1776,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "UUUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1734,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1291,
     "tokens_in": 2789,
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
     "start": 1292,
     "end": 1292,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1292,
     "end": 1733,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  }
 }
};
