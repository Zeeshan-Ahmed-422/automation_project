import logging

def run(**kwargs):
    """
    Extractor that properly handles data from previous steps
    """
    input_data = kwargs.get("input") or kwargs.get("content_list") or kwargs.get("data") or []
    
    logging.info(f"🔍 Extractor received: {len(input_data) if isinstance(input_data, list) else 0} items")
    
    # If input is empty, return empty
    if not input_data or not isinstance(input_data, list):
        logging.warning("❌ No data to extract from")
        return []
    
    # Return all items that have content
    extracted = []
    for item in input_data:
        if isinstance(item, dict) and item.get("content"):
            extracted.append(item)
    
    logging.info(f"✅ Extracted {len(extracted)} items with content")
    return extracted

def filter_data(**kwargs):
    """Simple filter - same as run() for now"""
    data = kwargs.get("data") or kwargs.get("input") or []
    if isinstance(data, list):
        filtered = [item for item in data if isinstance(item, dict) and item.get("content")]
        logging.info(f"🔧 Filtered to {len(filtered)} items with content")
        return filtered
    return []

def sort_data(**kwargs):
    """Simple sort by content length"""
    data = kwargs.get("data") or kwargs.get("input") or []
    if isinstance(data, list):
        sorted_data = sorted(data, key=lambda x: len(x.get("content", "")), reverse=True)
        logging.info(f"📈 Sorted {len(sorted_data)} items by content length")
        return sorted_data
    return []