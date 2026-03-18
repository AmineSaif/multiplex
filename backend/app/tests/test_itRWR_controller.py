import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import plotly.graph_objects as go

from app.itRWR_controller import run_itRWR_multipatient

class TestRunItRWR(unittest.TestCase):

    def _make_mock_fig(self):
        fig = MagicMock()
        fig.to_dict.return_value = {"data": [], "layout": {}}
        return fig

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_returns_figure(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp = MagicMock()
        mock_cp.missing_seeds = []
        mock_cp_cls.return_value = mock_cp

        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), ["layer1"])
        mock_mg_cls.return_value = mock_mg

        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv

        mock_get_layer_names.return_value = {"1": "Genes"}

        mock_record = MagicMock()
        mock_record.id = 42
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            result = run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneA"],
                nb_iterations=1,
                nb_nodes_per_layer=5,
                restart=0.7,
                user="alice",
                title="Test"
            )

        self.assertEqual(result, mock_fig)

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_saves_to_db(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp = MagicMock()
        mock_cp.missing_seeds = ["MissingGene"]
        mock_cp_cls.return_value = mock_cp
        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), [])
        mock_mg_cls.return_value = mock_mg
        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv
        mock_get_layer_names.return_value = {}
        mock_record = MagicMock()
        mock_record.id = 7
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneB"],
                nb_iterations=2,
                nb_nodes_per_layer=10,
                restart=0.5,
                user="bob",
                title="Titre"
            )

        mock_gh.objects.create.assert_called_once()
        call_kwargs = mock_gh.objects.create.call_args[1]
        self.assertEqual(call_kwargs["user"], "bob")
        self.assertEqual(call_kwargs["title"], "Titre")
        self.assertIn("Iterations", call_kwargs["parameters"])
        self.assertEqual(call_kwargs["parameters"]["Missing seeds"], ["MissingGene"])

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_creates_zip(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        from app.itRWR_controller import run_itRWR

        mock_cp = MagicMock()
        mock_cp.missing_seeds = []
        mock_cp_cls.return_value = mock_cp
        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (MagicMock(), [])
        mock_mg_cls.return_value = mock_mg
        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv
        mock_get_layer_names.return_value = {}
        mock_record = MagicMock()
        mock_record.id = 3
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneC"],
                nb_iterations=1,
                nb_nodes_per_layer=5,
                restart=0.7,
                user="u",
                title="t"
            )

        mock_create_zip.assert_called_once()

    @patch("app.itRWR_controller.shutil.rmtree")
    @patch("app.itRWR_controller.create_zip")
    @patch("app.itRWR_controller.GraphHistory")
    @patch("app.itRWR_controller.get_layer_names")
    @patch("app.itRWR_controller.GraphVisualizer")
    @patch("app.itRWR_controller.MultiplexGraph")
    @patch("app.itRWR_controller.CommunityProcessor")
    @patch("app.itRWR_controller.generate_config")
    @patch("os.makedirs")
    @patch("os.path.exists", return_value=True)
    @patch("os.chdir")
    def test_run_itRWR_graph_stats_5_nodes_10_edges(
        self, mock_chdir, mock_exists, mock_makedirs,
        mock_gen_config, mock_cp_cls, mock_mg_cls,
        mock_gv_cls, mock_get_layer_names,
        mock_gh, mock_create_zip, mock_rmtree
    ):
        """
        Vérifie que run_itRWR transmet correctement les statistiques
        d'un graphe avec 5 nœuds et 10 arêtes dans le dict params.
        """
        from app.itRWR_controller import run_itRWR

        mock_cp = MagicMock()
        mock_cp.missing_seeds = []
        mock_cp_cls.return_value = mock_cp

        # Graphe mocké retournant 5 nœuds et 10 arêtes (équivalent K5)
        mock_g = MagicMock()
        mock_g.number_of_nodes.return_value = 5
        mock_g.number_of_edges.return_value = 10
        mock_mg = MagicMock()
        mock_mg.get_graph.return_value = (mock_g, ["1"])
        mock_mg_cls.return_value = mock_mg

        mock_fig = self._make_mock_fig()
        mock_gv = MagicMock()
        mock_gv.create_interactive_graph.return_value = mock_fig
        mock_gv_cls.return_value = mock_gv
        mock_get_layer_names.return_value = {"1": "Genes"}
        mock_record = MagicMock()
        mock_record.id = 99
        mock_gh.objects.create.return_value = mock_record

        with tempfile.TemporaryDirectory() as tmpdir:
            run_itRWR(
                log_zip_dir=tmpdir,
                input_zip_path=os.path.join(tmpdir, "input.zip"),
                result_dir=tmpdir,
                liste_seeds=["GeneA"],
                nb_iterations=3,
                nb_nodes_per_layer=5,
                restart=0.7,
                user="testuser",
                title="K5 test"
            )

        mock_gh.objects.create.assert_called_once()
        call_kwargs = mock_gh.objects.create.call_args[1]
        self.assertEqual(call_kwargs["parameters"]["Number of nodes"], 5)
        self.assertEqual(call_kwargs["parameters"]["Number of edges"], 10)


class TestItRWRController(unittest.TestCase):
    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_calls_run_itRWR_for_each_patient(self, mock_run_itRWR):
        """
        Test run_itRWR_multipatient behavior.
        - Ensures run_itRWR is called once per patient.
        - Ensures each call receives the expected arguments.
        - Ensures the returned dictionary maps each patient to its corresponding figure.
        """
        log_zip_dir = "/tmp/log_zip"
        input_zip_path = "/tmp/input.zip"
        result_dir = "/tmp/result"
        dico_patient_seeds = {
            "BR664F": ["GENE1", "GENE2"],
            "BR101A": ["GENE3"],
        }
        nb_iterations = 5
        nb_nodes_per_layer = 10
        restart = 0.7
        user = "test_user"

        fig_br664f = MagicMock()
        fig_br664f.to_dict.return_value = {"data": [], "layout": {}}
        fig_br101a = MagicMock()
        fig_br101a.to_dict.return_value = {"data": [], "layout": {}}
        mock_run_itRWR.side_effect = [fig_br664f, fig_br101a]

        result = run_itRWR_multipatient(
            log_zip_dir=log_zip_dir,
            input_zip_path=input_zip_path,
            result_dir=result_dir,
            dico_patient_seeds=dico_patient_seeds,
            nb_iterations=nb_iterations,
            nb_nodes_per_layer=nb_nodes_per_layer,
            restart=restart,
            user=user,
        )

        self.assertEqual(mock_run_itRWR.call_count, 2)

        mock_run_itRWR.assert_any_call(
            log_zip_dir,
            input_zip_path,
            result_dir,
            ["GENE1", "GENE2"],
            nb_iterations,
            nb_nodes_per_layer,
            restart,
            user,
            "patient_BR664F",
        )
        mock_run_itRWR.assert_any_call(
            log_zip_dir,
            input_zip_path,
            result_dir,
            ["GENE3"],
            nb_iterations,
            nb_nodes_per_layer,
            restart,
            user,
            "patient_BR101A",
        )

        self.assertEqual(
            result,
            {
                "BR664F": fig_br664f,
                "BR101A": fig_br101a,
            },
        )

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_skips_empty_seed_patients(self, mock_run_itRWR):
        """
        Mixed test for run_itRWR_multipatient.
        - Ensures patients with empty seed lists are skipped.
        - Ensures processing continues for patients with non-empty seed lists.
        """
        fig = MagicMock()
        fig.to_dict.return_value = {"data": [], "layout": {}}
        mock_run_itRWR.return_value = fig
        result = run_itRWR_multipatient(
            log_zip_dir="/tmp/log_zip",
            input_zip_path="/tmp/input.zip",
            result_dir="/tmp/result",
            dico_patient_seeds={"BR664F": [], "BR101A": ["GENE3"]},
            nb_iterations=5,
            nb_nodes_per_layer=10,
            restart=0.7,
            user="test_user",
        )

        self.assertEqual(mock_run_itRWR.call_count, 1)
        self.assertIn("BR101A", result)
        self.assertNotIn("BR664F", result)

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_raises_when_all_patients_have_empty_seeds(self, mock_run_itRWR):
        """
        Negative test for run_itRWR_multipatient.
        - Ensures a ValueError is raised if no patient has any seeds.
        """
        with self.assertRaises(ValueError) as exc:
            run_itRWR_multipatient(
                log_zip_dir="/tmp/log_zip",
                input_zip_path="/tmp/input.zip",
                result_dir="/tmp/result",
                dico_patient_seeds={"BR664F": [], "BR101A": []},
                nb_iterations=5,
                nb_nodes_per_layer=10,
                restart=0.7,
                user="test_user",
            )

        self.assertEqual(str(exc.exception), "No patients with seeds provided.")
        mock_run_itRWR.assert_not_called()

    @patch("app.itRWR_controller.run_itRWR")
    def test_run_itRWR_multipatient_raises_when_no_patient_provided(self, mock_run_itRWR):
        """
        Negative test for run_itRWR_multipatient.
        - Ensures a ValueError is raised when no patient dictionary is provided.
        """
        with self.assertRaises(ValueError) as exc:
            run_itRWR_multipatient(
                log_zip_dir="/tmp/log_zip",
                input_zip_path="/tmp/input.zip",
                result_dir="/tmp/result",
                dico_patient_seeds={},
                nb_iterations=5,
                nb_nodes_per_layer=10,
                restart=0.7,
                user="test_user",
            )

        self.assertEqual(str(exc.exception), "No patient seeds provided.")
        mock_run_itRWR.assert_not_called()


if __name__ == "__main__":
    unittest.main()
