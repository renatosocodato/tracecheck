"""Compile the tokenizer for tokenizers 1.0 prior to encoding."""
from retrieval import embed
old=embed.Embed.__init__
def init(self,path):
    old(self,path)
    if not hasattr(self.tok,'encode'):self.tok=self.tok.compile()
embed.Embed.__init__=init
if __name__=='__main__':embed.main()
