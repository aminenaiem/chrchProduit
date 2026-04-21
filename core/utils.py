# core/utils.py

def filter_products(products, query):
    """
    Filtre les produits pour ne garder que ceux qui sont pertinents par rapport à la requête.
    Élimine les accessoires (câbles, chargeurs, coques, etc.) si la requête est un modèle de téléphone.
    """
    # Liste de mots-clés d'accessoires (en minuscules)
    accessory_keywords = [
        'cable', 'chargeur', 'coque', 'étui', 'film', 'protection', 'verre trempé',
        'adaptateur', 'batterie', 'kit', 'support', 'sac', 'sacoche', 'housse',
        'écouteur', 'casque', 'power bank', 'batterie externe', 'câble', 'adaptateur secteur',
        'trotte', 'coque', 'coques', 'charge', 'chargeur', 'cable', 'câble', 'adaptateur'
    ]
    
    # Si la requête est courte (ex: "iphone", "samsung"), on applique le filtre
    # Sinon, on laisse passer (l'utilisateur a précisé)
    if len(query.split()) <= 2:  # requête simple
        filtered = []
        for p in products:
            name_lower = p['name'].lower()
            # Vérifier si le nom contient un mot d'accessoire
            if any(keyword in name_lower for keyword in accessory_keywords):
                # C'est un accessoire, on ne le garde pas
                continue
            filtered.append(p)
        return filtered
    return products