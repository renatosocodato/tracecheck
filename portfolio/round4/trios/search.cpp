// Exploratory search for a catalogue requiring three different continuations.
#include <algorithm>
#include <array>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Mask = unsigned long long;
struct Window { int start, end; bool has(int i) const {return start<=i && i<end;} };
template<int n> void scan(int trials, int length, bool grid){
    mt19937 rng(421);

    vector<Window> w;
    for(int len=1;len<=length;++len)
        for(int i=0;i+len<=n;++i) w.push_back({i,i+len});
    int m=w.size();
    for(int trial=0;trial<trials;++trial){
        int node[n+1], t[n], lo[n], hi[n], low=0, high=0;
        int digits=trial/2;
        for(int &v:node){
            v=3+(grid ? digits%2 : rng()%2);
            digits/=2;
        }
        for(int i=0;i<n;++i){
            t[i]=1+(grid ? digits%3 : rng()%3);
            digits/=3;
            low+=(lo[i]=node[i]+node[i+1]-6);
            high+=(hi[i]=2*t[i]);
        }
        if(grid ? high==low : high-low<5) continue;
        int phase=grid ? trial%2 : rng()%2;
        array<int,5> tau;
        for(int i=0;i<5;++i){
            tau[i]=10*low+(2*i+1)*(high-low);
            if(!grid && trial%2) tau[i]=10*low+1+rng()%(10*(high-low));
        }
        sort(tau.begin(),tau.end());
        if(adjacent_find(tau.begin(),tau.end())!=tau.end()) continue;
        int rank[31]={};
        for(int i=low;i<=high;++i) for(int v:tau) rank[i]+=v<=10*i;
        Mask bad[14][14][6]={};
        for(int a=0;a<m;++a) for(int b=a+1;b<m;++b){
            // Parts outside, first only, second only, overlap.
            int L[4]={},U[4]={};
            for(int i=0;i<n;++i){
                int g=w[a].has(i)+2*w[b].has(i);
                L[g]+=lo[i]; U[g]+=hi[i];
            }
            for(int x=phase-2;x<=U[1]+U[3];x+=2)
            for(int y=phase-2;y<=U[2]+U[3];y+=2){
                int l=31,u=-1;
                for(int h=max({L[3],x-U[1],y-U[2]});h<=min({U[3],x+2-L[1],y+2-L[2]});++h){
                    l=min(l,h+max(L[1],x-h)+max(L[2],y-h)+L[0]);
                    u=max(u,h+min(U[1],x+2-h)+min(U[2],y+2-h)+U[0]);
                }
                if(u<l) continue;
                for(int k=1;k<=rank[u]-rank[l];++k){
                    bad[a][b][k]|=1ULL<<((x+2)/2);
                    bad[b][a][k]|=1ULL<<((y+2)/2);
                }
            }
        }
        for(int a=0;a<m;++a) for(int k=1;k<=5;++k)
        for(int b=0;b<m;++b) if(bad[a][b][k])
        for(int c=b+1;c<m;++c) if(bad[a][b][k]&bad[a][c][k])
        for(int d=c+1;d<m;++d){
            auto B=bad[a][b][k],C=bad[a][c][k],D=bad[a][d][k];
            if(!(B&D)||!(C&D)||(B&C&D)) continue;
            bool ok=true;
            for(int i:{a,b,c,d}) for(int j:{a,b,c,d}) for(int z:{a,b,c,d})
                if(i!=j && i!=z && j<z && !(bad[i][j][k]&bad[i][z][k])) ok=false;
            if(!ok) continue;
            if(grid) cout<<n<<" "<<length<<" ";
            cout<<trial<<" "<<k<<" ";
            for(int v:t) cout<<v;
            cout<<" ";
            for(int v:node) cout<<v;
            cout<<" "<<phase;
            for(int v:tau) cout<<" "<<v;
            for(int i:{a,b,c,d}){
                cout<<" ";
                for(int j=w[i].start;j<w[i].end;++j) cout<<char('A'+j);
            }
            cout<<endl;
            goto next_case;
        }
        next_case:;
    }
}

int main(int argc, char **argv){
    if(argc==1) scan<5>(30000,4,false);
    else if(string(argv[1])=="grid"){
        for(int length:{2,3}){
            scan<4>(5184,length,true);
            scan<5>(31104,length,true);
        }
    } else if(string(argv[1])=="pilot") scan<4>(60000,3,false);
    else return 1;
}
