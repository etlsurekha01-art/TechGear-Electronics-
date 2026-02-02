"""
Product Name Extraction Utility for TechGear Electronics Chatbot

This module extracts specific product names from user queries and bot responses
to enable context-aware follow-up questions.

Author: TechGear Electronics
Date: February 2, 2026
"""

import re
from typing import Optional, List


# Common product patterns in our catalog
PRODUCT_PATTERNS = [
    # SmartWatch patterns
    r"SmartWatch\s+(?:Pro\s+X|Elite\s+2\.0|Sport\s+Z|Kids\s+Safe|Business\s+Pro|Ultra\s+Rugged|Fashion\s+Series|Hybrid\s+Classic|Gaming\s+Edition|Medical\s+Plus|Luxury\s+Gold|Teen\s+Edition|Senior\s+Care|Outdoor\s+Explorer|Running\s+Coach|Golf\s+Edition|Diving\s+Pro|Cycling\s+Pro|Mountain\s+Climb)",
    
    # Fitness Band patterns
    r"Fitness\s+(?:Band\s+(?:Active|Pro\s+Max|Swim\s+Pro|Yoga\s+Master)|Tracker\s+Mini|Ring\s+Smart)",
    
    # Earbuds patterns
    r"(?:Wireless\s+Earbuds|True\s+Wireless\s+Earbuds|Gaming\s+Earbuds|Sleep\s+Earbuds|Hearing\s+Aid\s+Earbuds|Kids\s+Earbuds)\s+[A-Za-z\s]+",
    r"Neckband\s+Earphones\s+Pro",
    
    # Headphones patterns
    r"Over-Ear\s+Headphones\s+(?:Studio|ANC\s+Premium)",
    r"Gaming\s+Headset\s+RGB\s+Pro",
    r"DJ\s+Headphones\s+Professional",
    r"Bone\s+Conduction\s+Headphones",
    r"Wireless\s+Headphones\s+Foldable",
    
    # Speaker patterns
    r"Bluetooth\s+Speaker\s+(?:Portable\s+Mini|Party\s+Beast|Outdoor\s+Rugged)",
    r"Smart\s+Speaker\s+Voice\s+Assistant",
    r"Soundbar\s+Home\s+Theater",
    r"Conference\s+Speaker\s+Pro",
    
    # Power Bank patterns
    r"Power\s+Bank\s+(?:Ultra|Mini|Pro|Solar|Wireless|Gaming\s+RGB|Ultra\s+Slim|Rugged|Laptop)\s+\d+mAh",
    
    # Charger patterns
    r"(?:Wireless\s+Charger|USB\s+Wall\s+Charger|Car\s+Charger)\s+[A-Za-z\s0-9\-]+",
    
    # Phone Case patterns
    r"Phone\s+Case\s+(?:Rugged\s+Armor|Clear\s+Transparent|Wallet\s+Leather|Magnetic\s+MagSafe)",
    
    # Computer Accessories patterns
    r"(?:Wireless\s+Mouse|Mouse\s+Pad|Keyboard)\s+[A-Za-z\s]+",
    r"Webcam\s+(?:1080p\s+Full\s+HD|4K\s+Ultra\s+HD|Ring\s+Light)",
    r"USB\s+Hub\s+[A-Za-z0-9\-]+",
    r"Docking\s+Station\s+[A-Za-z\s]+",
    
    # Storage patterns
    r"(?:MicroSD\s+Card|SD\s+Card|USB\s+Flash\s+Drive|External\s+SSD|External\s+HDD)\s+[A-Za-z0-9\s]+",
    
    # Networking patterns
    r"WiFi\s+(?:Router|Mesh\s+System|Extender)\s+[A-Za-z0-9\s]+",
]


def extract_product_name(text: str) -> Optional[str]:
    """
    Extract product name from text using pattern matching.
    
    Args:
        text: User query or bot response text
        
    Returns:
        Extracted product name or None if no match found
        
    Examples:
        >>> extract_product_name("Tell me about SmartWatch Mountain Climb")
        'SmartWatch Mountain Climb'
        
        >>> extract_product_name("What is warranty of SmartWatch Pro X?")
        'SmartWatch Pro X'
        
        >>> extract_product_name("What is the price of it?")
        None
    """
    if not text:
        return None
    
    # Try each pattern
    for pattern in PRODUCT_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # Return the matched product name, cleaned up
            product_name = match.group(0).strip()
            # Normalize spacing
            product_name = re.sub(r'\s+', ' ', product_name)
            return product_name
    
    # Fallback: Look for common product keywords followed by capitalized words
    # This catches products not in our predefined patterns
    fallback_pattern = r'(?:about|for|of)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z0-9\.]+){1,4})'
    match = re.search(fallback_pattern, text)
    if match:
        product_name = match.group(1).strip()
        # Only return if it looks like a product name (2-5 words, mostly capitalized)
        words = product_name.split()
        if 2 <= len(words) <= 5 and sum(1 for w in words if w[0].isupper()) >= len(words) * 0.6:
            return product_name
    
    return None


def extract_product_from_response(response: str) -> Optional[str]:
    """
    Extract product name from bot response.
    Often the response will mention the product name explicitly.
    
    Args:
        response: Bot's response text
        
    Returns:
        Extracted product name or None
        
    Examples:
        >>> extract_product_from_response("The SmartWatch Mountain Climb has...")
        'SmartWatch Mountain Climb'
    """
    if not response:
        return None
    
    # Try direct product pattern matching first
    product = extract_product_name(response)
    if product:
        return product
    
    # Look for "Product:" prefix (common in our responses)
    product_prefix_pattern = r'Product:\s*([A-Z][A-Za-z]+(?:\s+[A-Za-z0-9\.]+){1,4})'
    match = re.search(product_prefix_pattern, response)
    if match:
        return match.group(1).strip()
    
    return None


def extract_all_products(text: str) -> List[str]:
    """
    Extract all product names mentioned in text.
    
    Args:
        text: Text to search for product names
        
    Returns:
        List of all found product names (may be empty)
    """
    products = []
    
    for pattern in PRODUCT_PATTERNS:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            product_name = match.group(0).strip()
            product_name = re.sub(r'\s+', ' ', product_name)
            if product_name not in products:
                products.append(product_name)
    
    return products


def is_product_specific_query(query: str) -> bool:
    """
    Check if query is asking about a specific product attribute
    (like price, warranty, features) without naming the product.
    
    Args:
        query: User's query
        
    Returns:
        True if query is product-specific but doesn't mention product name
        
    Examples:
        >>> is_product_specific_query("What is the warranty?")
        True
        
        >>> is_product_specific_query("What is warranty of SmartWatch Pro X?")
        False  (product name is mentioned)
        
        >>> is_product_specific_query("Hello")
        False
    """
    query_lower = query.lower().strip()
    
    # Check if product is mentioned
    if extract_product_name(query):
        return False  # Product name is mentioned, not ambiguous
    
    # Check for product-specific question patterns
    product_specific_patterns = [
        r'\b(?:what|tell|show|give)\s+(?:is|me|about)?\s*(?:the|its)?\s*(?:price|cost|warranty|features|specs|specifications|battery|display|color|colors|size|weight|dimensions)\b',
        r'\b(?:how much|price|cost)\b',
        r'\b(?:warranty|guarantee)\b',
        r'\b(?:available|stock|buy|purchase)\b',
        r'\b(?:it|this|that)\b',
    ]
    
    for pattern in product_specific_patterns:
        if re.search(pattern, query_lower):
            return True
    
    return False
