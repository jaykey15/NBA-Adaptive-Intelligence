import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_availability_table_v1921 import glyph_rows,header_columns,cells,LABELS
def make(text,x,y):
    return [dict(text=c,x0=x+i*.5,top=y,bottom=y+5) for i,c in enumerate(text)]
class TestIndependentTable(unittest.TestCase):
    def test_header_and_columns(self):
        starts=[20,110,190,250,400,550,630]
        chars=sum([make(s,x,50) for s,x in zip(LABELS,starts)],[])
        self.assertEqual(header_columns(glyph_rows(chars)[0][1]),starts)
        values=["01/03/2022","08:00(ET)","DET@MIL","DetroitPistons","Example,Player","Out",""]
        row=sum([make(s,x,75) for s,x in zip(values,starts)],[])
        self.assertEqual(cells(glyph_rows(row)[0][1],starts),values)
    def test_rows(self):
        self.assertEqual(len(glyph_rows(make("A",20,10)+make("B",40,30))),2)
if __name__=="__main__":unittest.main()
