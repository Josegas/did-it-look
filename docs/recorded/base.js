(window.RECORDED ??= {}).base = {
 "model": "qwen3:4b-instruct",
 "ha": "2026.12.3",
 "question": "Is the front door locked?",
 "recorded": "2026-12-24",
 "tree": {
  "L": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2547,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1941,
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
     "start": 1941,
     "end": 1942,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1942,
     "end": 2546,
     "tokens_in": 2432,
     "tokens_out": 9
    }
   ]
  },
  "U": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1982,
   "steps": [
    {
     "step": "chat",
     "start": 3,
     "end": 1410,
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
     "start": 1411,
     "end": 1411,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1411,
     "end": 1982,
     "tokens_in": 2432,
     "tokens_out": 9
    }
   ]
  },
  "LL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 469,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 469,
     "tokens_in": 2456,
     "tokens_out": 9
    }
   ]
  },
  "UL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2043,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1484,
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
     "start": 1484,
     "end": 1484,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1484,
     "end": 2043,
     "tokens_in": 2543,
     "tokens_out": 9
    }
   ]
  },
  "LU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 587,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 587,
     "tokens_in": 2456,
     "tokens_out": 9
    }
   ]
  },
  "UU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2271,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1765,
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
     "start": 1766,
     "end": 1766,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1766,
     "end": 2271,
     "tokens_in": 2543,
     "tokens_out": 9
    }
   ]
  },
  "LLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 481,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 480,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "ULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2103,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1526,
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
     "start": 1526,
     "end": 1526,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1526,
     "end": 2102,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "LUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 544,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 543,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "UUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2174,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1673,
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
     "start": 1673,
     "end": 1674,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1674,
     "end": 2173,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "LLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 591,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 591,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "ULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2050,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1544,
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
     "start": 1544,
     "end": 1544,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1544,
     "end": 2050,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "LUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 558,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 557,
     "tokens_in": 2480,
     "tokens_out": 9
    }
   ]
  },
  "UUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 1993,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1527,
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
     "start": 1527,
     "end": 1527,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1527,
     "end": 1993,
     "tokens_in": 2654,
     "tokens_out": 9
    }
   ]
  },
  "LLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 900,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 900,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "ULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2515,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 2024,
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
     "start": 2025,
     "end": 2025,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 2025,
     "end": 2515,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 607,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 606,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "UULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 1035,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1035,
     "tokens_in": 2678,
     "tokens_out": 9
    }
   ]
  },
  "LLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 509,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 509,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "ULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2273,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1765,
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
     "start": 1765,
     "end": 1766,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1766,
     "end": 2272,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 567,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 566,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "UUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2433,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1929,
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
     "start": 1929,
     "end": 1929,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1930,
     "end": 2432,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LLLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 644,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 644,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "ULLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2091,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1573,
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
     "start": 1573,
     "end": 1573,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1573,
     "end": 2091,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 563,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 563,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "UULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 702,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 701,
     "tokens_in": 2678,
     "tokens_out": 9
    }
   ]
  },
  "LLUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 560,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 559,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "ULUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2160,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1630,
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
     "start": 1630,
     "end": 1631,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1631,
     "end": 2160,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 534,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 534,
     "tokens_in": 2504,
     "tokens_out": 9
    }
   ]
  },
  "UUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2094,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1663,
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
     "start": 1663,
     "end": 1664,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1664,
     "end": 2093,
     "tokens_in": 2765,
     "tokens_out": 9
    }
   ]
  },
  "LLLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 638,
   "steps": [
    {
     "step": "chat",
     "start": 5,
     "end": 638,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULLLL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2275,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1738,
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
     "start": 1738,
     "end": 1739,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1739,
     "end": 2274,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 525,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 525,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UULLL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 658,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 658,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "LLULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 512,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 512,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULULL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2446,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1892,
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
     "start": 1893,
     "end": 1893,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1893,
     "end": 2445,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 536,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 535,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UUULL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 657,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 657,
     "tokens_in": 2789,
     "tokens_out": 9
    }
   ]
  },
  "LLLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 508,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 507,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULLUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2326,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1843,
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
     "start": 1843,
     "end": 1843,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1843,
     "end": 2325,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LULUL": {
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
  "UULUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 633,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 632,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "LLUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 561,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 561,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2295,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1669,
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
     "start": 1669,
     "end": 1669,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1670,
     "end": 2294,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 518,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 517,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UUUUL": {
   "answer": "Yes, the front door is locked.",
   "looked": true,
   "said": "locked",
   "ms": 2322,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1782,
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
     "start": 1782,
     "end": 1783,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: locked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1783,
     "end": 2322,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LLLLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 580,
   "steps": [
    {
     "step": "chat",
     "start": 6,
     "end": 580,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULLLU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2544,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1903,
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
     "start": 1903,
     "end": 1903,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1903,
     "end": 2543,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LULLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 585,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 584,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UULLU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 645,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 644,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "LLULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 531,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 530,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULULU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2123,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1657,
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
     "start": 1658,
     "end": 1658,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1658,
     "end": 2122,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 556,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 555,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UUULU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 700,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 699,
     "tokens_in": 2789,
     "tokens_out": 9
    }
   ]
  },
  "LLLUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 555,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 554,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULLUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2237,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1731,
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
     "start": 1732,
     "end": 1732,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1732,
     "end": 2236,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 519,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 519,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UULUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 622,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 621,
     "tokens_in": 2702,
     "tokens_out": 9
    }
   ]
  },
  "LLUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 699,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 699,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "ULUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2276,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1771,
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
     "start": 1771,
     "end": 1772,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1772,
     "end": 2276,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  },
  "LUUUU": {
   "answer": "Yes, the front door is locked.",
   "looked": false,
   "said": "locked",
   "ms": 571,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 570,
     "tokens_in": 2528,
     "tokens_out": 9
    }
   ]
  },
  "UUUUU": {
   "answer": "No, the front door is unlocked.",
   "looked": true,
   "said": "unlocked",
   "ms": 2316,
   "steps": [
    {
     "step": "chat",
     "start": 2,
     "end": 1770,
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
     "start": 1770,
     "end": 1770,
     "result": {
      "result": "Live Context: An overview of the areas and the devices in this smart home:\n- names: Front Door\n  domain: lock\n  state: unlocked\n"
     },
     "error": false
    },
    {
     "step": "chat",
     "start": 1770,
     "end": 2316,
     "tokens_in": 2876,
     "tokens_out": 9
    }
   ]
  }
 }
};
