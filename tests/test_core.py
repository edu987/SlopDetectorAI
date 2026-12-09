import unittest, tempfile
from pathlib import Path
import numpy as np, cv2
from core.visual import analyze_visual
from core.text_analysis import lexical_similarity, analyze_text
from core.scoring import calculate_scores
from core.database import init_db, save_analysis, list_analyses, load_analysis
from core.reporting import make_html_report
from core.batch_analysis import compare_two

class CoreTests(unittest.TestCase):
    def test_text_similarity_identical(self):
        self.assertGreater(lexical_similarity("Olá mundo, este é um teste", "Olá mundo, este é um teste"), .99)
    def test_text_similarity_different(self):
        self.assertLess(lexical_similarity("receita de bolo de chocolate", "futebol campeonato time"), .4)
    def test_generic_phrase_detection(self):
        r=analyze_text("Olá pessoal, neste vídeo vamos descobrir. Deixe seu like.")
        self.assertGreater(len(r["generic_phrase_matches"]), 0)
    def test_visual_repeated_frames(self):
        frame=np.zeros((120,160,3),dtype=np.uint8)
        frames=[{"time":i,"frame":frame.copy()} for i in range(5)]
        r=analyze_visual(frames)
        self.assertEqual(r["visual_repetition"],100.0)
    def test_visual_varied_frames(self):
        frames=[]
        for i in range(5):
            frame=np.zeros((120,160,3),dtype=np.uint8)
            cv2.putText(frame,str(i),(20+i*5,70),cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)
            frames.append({"time":i,"frame":frame})
        r=analyze_visual(frames)
        self.assertEqual(r["sampled_frames"],5)
    def test_batch_visual_comparison(self):
        frame=np.zeros((100,120,3),dtype=np.uint8)
        vis=analyze_visual([{"time":0,"frame":frame},{"time":1,"frame":frame}])
        a={"video":{"filename":"a.mp4"},"visual":vis,"transcript":"mesmo roteiro","audio":{}}
        b={"video":{"filename":"b.mp4"},"visual":vis,"transcript":"mesmo roteiro","audio":{}}
        self.assertGreater(compare_two(a,b)["combined_similarity"],90)
    def test_score_range(self):
        r=calculate_scores({"visual_repetition":100,"low_diversity":100},
            {"script_repetition":100},0,{"available":False,"signal":0},0)
        self.assertGreaterEqual(r["repetitive_content_index"],0)
        self.assertLessEqual(r["repetitive_content_index"],100)
    def test_database_roundtrip(self):
        init_db()
        result={"video":{"filename":"test.mp4"},"scores":{"repetitive_content_index":12,"band":"Baixo"},"transcript":"","coverage":{}}
        aid=save_analysis(result)
        self.assertIsNotNone(load_analysis(aid))
        self.assertGreaterEqual(len(list_analyses()),1)

if __name__=="__main__": unittest.main()
