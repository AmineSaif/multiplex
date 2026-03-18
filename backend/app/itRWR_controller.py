from .itRWR.communityProcessor import *
from .graph.multiplex_graph import MultiplexGraph
from .visualization.graph_visualizer import GraphVisualizer
from history.models import GraphHistory
from .utils.misc import create_zip
import os
from django.conf import settings
from .utils.multixrank_config import generate_config, get_layer_names

from time import perf_counter
from datetime import timedelta, datetime
from zoneinfo import ZoneInfo
import shutil 

import cProfile

def run_itRWR(
  log_zip_dir,
  input_zip_path,
  result_dir,
  liste_seeds,
  nb_iterations,
  nb_nodes_per_layer,
  restart,
  user,
  title,
):
    """
    Runs the itRWR algorithm on a multiplex.
    
    Params:
      liste_seeds: List of seed nodes.
      nb_iterations: Number of iterations.
      nb_nodes_per_layer: Nodes per layer for the final graph.
      
    Returns:
      An interactive graph created from the results.
    """
    sample_name = datetime.now(ZoneInfo("Europe/Paris")).strftime("%d-%m-%Y_%H-%M-%S")
    output_dir = os.path.join(result_dir,sample_name)
    
    if not os.path.exists(output_dir): os.makedirs(output_dir)

    os.chdir(output_dir)

    config_filename = f"config.yml"
    seeds_filename = f"seeds.txt"

    dir_result_name = f"result_{nb_iterations}"
    interactive_graph_path= os.path.join(dir_result_name, "interactive_graph.html")

    # ### profiler
    # pr = cProfile.Profile()
    # pr.enable()
    # ###

    generate_config(input_zip_path, nb_iterations, liste_seeds, restart, output_dir)
    processorCommunity = CommunityProcessor(
            path=output_dir,
            config_file=config_filename,
            out_folder=dir_result_name,
            seeds_file=seeds_filename,
            nb_iterations=nb_iterations,
            nb_nodes_per_layer=nb_nodes_per_layer
        )
    
    processorCommunity.run()
    missing_seeds = processorCommunity.missing_seeds
    
    sif_file = os.path.join(output_dir, dir_result_name, "ranking_final.sif")
    ranking_file = os.path.join(output_dir, dir_result_name, "ranking_final.csv")
    
    # Construction du graphe multiplex
    multiplex_graph = MultiplexGraph(sif_file, ranking_file)
    G, layers = multiplex_graph.get_graph()
    node_count = G.number_of_nodes()
    edge_count = G.number_of_edges()
    
    # Création et sauvegarde du graphe interactif
    visualizer = GraphVisualizer(G, layers)

    params = {
        "Iterations": nb_iterations,
        "Number of nodes per layer": nb_nodes_per_layer,
        "Number of nodes": node_count,
        "Number of edges": edge_count,
        "Seeds": liste_seeds,
        "Missing seeds": missing_seeds,
        "Restart (%)": restart
    }

    layer_names = get_layer_names(output_dir)

    # Création de la figure interactive Plotly
    fig = visualizer.create_interactive_graph(interactive_graph_path, seeds=liste_seeds, params=params, layer_names=layer_names)
    
    # Convertir la figure en JSON pour stocker toute sa configuration
    fig_json = fig.to_dict()


    # Sauvegarde de la configuration du graphe dans la base de données
    graph_record = GraphHistory.objects.create(
      user=user,
      title=title,
      graph_json=fig_json,
      parameters=params,
      result_folder=sample_name
    )
    print(f"GraphHistory record created with ID: {graph_record.id}")

    new_output_dir_name = f"{sample_name}#{graph_record.id}"


    create_zip(
      source_folder=output_dir,
      zip_filename=new_output_dir_name,
      output_dir=log_zip_dir
    )


    if os.path.exists(result_dir):
        try:
            shutil.rmtree(result_dir)
            print(f"Dossier result_dir supprimé : {result_dir}")
        except Exception as e:
            print(f"Erreur lors de la suppression de result_dir : {e}")
    
    # pr.disable()
    # # dump fichier utilisable par snakeviz
    # pr.dump_stats("cProfile.prof")
   

    return fig

def run_itRWR_multipatient(log_zip_dir, input_zip_path, result_dir, dico_patient_seeds, nb_iterations, nb_nodes_per_layer, restart, user):
    """
    Runs the itRWR algorithm on a multiplex for multiple patients.
    
    Params:
      log_zip_dir: Directory to save the zip file containing logs and results.
      input_zip_path: Path to the input multiplex zip file.
      result_dir: Directory to save intermediate results.
      dico_patient_seeds: Dictionnary patient -> list of seeds {str: [str]}.
      nb_iterations: Number of iterations.
      nb_nodes_per_layer: Nodes per layer for the final graph.
      restart: Restart probability.
      user: User identifier.
    Returns:
      A dictionary of interactive graphs created from the results, one per patient.
    """

    figs = {}
    if not dico_patient_seeds or not isinstance(dico_patient_seeds, dict):
      raise ValueError("No patient seeds provided.")

    for patient, seeds in dico_patient_seeds.items():
      if not isinstance(seeds, list) or len(seeds) == 0:
        print(f"Warning: patient {patient} has no seeds and will be skipped.")
        continue

      print(
        f"Running itRWR for patient: {patient} with seeds: {seeds} "
        f"nb_iterations: {nb_iterations} nb_nodes_per_layer: {nb_nodes_per_layer} restart: {restart}"
      )
      fig = run_itRWR(
        log_zip_dir,
        input_zip_path,
        result_dir,
        seeds,
        nb_iterations,
        nb_nodes_per_layer,
        restart,
        user,
        f"patient_{patient}",
      )
      fig.update_layout(title=f"Patient {patient}")
      figs[patient] = fig

    if len(figs) == 0:
      raise ValueError("No patients with seeds provided.")

    return figs

    
