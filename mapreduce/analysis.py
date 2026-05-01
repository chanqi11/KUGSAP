from database.mongodb import db
from collections import defaultdict


def disease_map_reduce():
   

    map_function = """
    function() {
        if (this.hastalik) {
            emit(this.hastalik, 1);
        }
    }
    """

    reduce_function = """
    function(key, values) {
        return Array.sum(values);
    }
    """

    db.command({
        "mapReduce": "patients",
        "map": map_function,
        "reduce": reduce_function,
        "out": "mapreduce_results"
    })

    results_collection = db["mapreduce_results"]
    results = list(results_collection.find({}))

    clean_results = []

    for item in results:
        clean_results.append({
            "hastalik": str(item["_id"]),
            "sayi": int(item["value"])
        })

    clean_results.sort(key=lambda x: x["sayi"], reverse=True)

    return clean_results


#Demo kısmı
def simulate_map_phase(limit=100):
   

    sample_data = list(db["patients"].find().limit(limit))

    mapped = []

    for item in sample_data:
        if item.get("hastalik"):
            mapped.append({
                "key": item.get("hastalik"),
                "value": 1
            })

    return mapped



def simulate_reduce_phase(mapped_data):
    """
    Reduce aşamasını simüle eder
    """

    reduced = defaultdict(int)

    for item in mapped_data:
        reduced[item["key"]] += item["value"]

    return dict(reduced)

def simulate_shuffle_phase(mapped_data):
    """
    Shuffle aşaması:
    Aynı key'leri gruplayıp liste haline getirir
    """

    grouped = {}

    for item in mapped_data:
        key = item["key"]

        if key not in grouped:
            grouped[key] = []

        grouped[key].append(item["value"])

    return grouped