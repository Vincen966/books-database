"""
Preparazione dati ottimizzati per la dashboard
"""

class DashboardDataPrep:
    
    def prepare_home_summary(self) -> Dict:
        """
        Dati per la homepage:
        - KPI principali (totale libri, prezzo medio, rating medio)
        - Ultimi 5 libri aggiunti
        - Top 5 categorie
        - Grafico distribuzione prezzi
        """
    
    def prepare_category_page_data(self, category: str) -> Dict:
        """
        Dati per pagina singola categoria:
        - Statistiche categoria
        - Lista libri della categoria
        - Confronto con altre categorie
        """
    
    def prepare_charts_data(self) -> Dict:
        """
        Dati per tutti i grafici:
        - price_distribution: [prezzi] per istogramma
        - rating_counts: {1: 50, 2: 120, ...} per bar chart
        - category_sizes: {cat: count} per pie chart
        - price_by_category: {cat: avg_price} per bar chart
        """
    
    def prepare_search_index(self) -> List[Dict]:
        """
        Indice ottimizzato per ricerca rapida:
        - Lista di tutti i titoli + ID
        - Pre-calcolato per autocomplete
        """
    
    def cache_dashboard_data(self, cache_file='dashboard_cache.json'):
        """
        Salva tutti i dati pre-calcolati in un file JSON
        La dashboard li caricherà velocemente senza query DB
        """
