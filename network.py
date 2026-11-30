import numpy as np
import torch
from torch import nn

############################################################################
'''
ResNet in the whole space with Relu activations.
'''

class l2reluw(nn.Module): # l2relu in the whole space, no trig basis
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]
        if type == "u":
            outdim = config["eqn_config"]["d_c"]
        elif type == "G":
            outdim = self.dim
        elif type == "V0":
            outdim = 1
        self.linear1 = nn.Linear(self.dim, net_size[0])
        self.linear2 = nn.Linear(net_size[1], outdim)
        self.activate = nn.ReLU()

    def forward(self, x):
        # x is N x d, output is N x 1
        NN_out = self.linear1(x)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out

class l2reluw_t(nn.Module): # l2relu in the whole space, no trig basis, t is input
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]
        if type == "u":
            outdim = config["eqn_config"]["d_c"]
        elif type == "G":
            outdim = self.dim
        elif type == "V0":
            outdim = 1
        self.linear1 = nn.Linear(self.dim + 1, net_size[0])
        self.linear2 = nn.Linear(net_size[1], outdim)
        self.activate = nn.ReLU()

    def forward(self, t, x):
        # x is N x d, output is N x 1
        t_vec = t * x.new_ones((x.shape[0], 1))
        tx = torch.cat((t_vec,x), dim=-1)
        NN_out = self.linear1(tx)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out

################################################################################
'''
ResNet in the whole space with Tanh activations.
'''

class l2tanh(nn.Module): # l2relu in the whole space, no trig basis
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]
        if type == "u":
            outdim = config["eqn_config"]["d_c"]
        elif type == "G":
            outdim = self.dim
        elif type == "V0":
            outdim = 1
        self.linear1 = nn.Linear(self.dim, net_size[0])
        self.linear2 = nn.Linear(net_size[1], outdim)
        self.activate = nn.Tanh()

    def forward(self, x):
        # x is N x d, output is N x 1
        NN_out = self.linear1(x)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out

class l2tanh_t(nn.Module): # l2relu in the whole space, no trig basis, t is input
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]
        if type == "u":
            outdim = config["eqn_config"]["d_c"]
        elif type == "G":
            outdim = self.dim
        elif type == "V0":
            outdim = 1
        self.linear1 = nn.Linear(self.dim + 1, net_size[0])
        self.linear2 = nn.Linear(net_size[1], outdim)
        self.activate = nn.Tanh()

    def forward(self, t, x):
        # x is N x d, output is N x 1
        t_vec = t * x.new_ones((x.shape[0], 1))
        tx = torch.cat((t_vec,x), dim=-1)
        NN_out = self.linear1(tx)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out

################################################################################

'''
The scorenet learns a flow of measure, organized as a feedforward neural
network (not ResNet) with Tanh activation.
'''
class Scorenetf(nn.Module):
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]

        self.linear1 = nn.Linear(self.dim, net_size[0])
        self.linear2 = nn.Linear(net_size[1], self.dim)
        self.activate = nn.Tanh()

    def forward(self, x):
        NN_out = self.linear1(x)
        NN_out = self.activate(NN_out)
        NN_out = self.linear2(NN_out)
        return NN_out

class Scorenetf_t(nn.Module):
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]

        self.linear1 = nn.Linear(self.dim + 1, net_size[0])
        self.linear2 = nn.Linear(net_size[1], self.dim)
        self.activate = nn.Tanh()
    def forward(self, t, x):
        # Time t formed as an entry
        t_vec = t * torch.ones(x.shape[0],1).to(self.device)
        tx = torch.cat((t_vec,x), dim=-1)
        NN_out = self.linear1(tx)
        NN_out = self.activate(NN_out)
        NN_out = self.linear2(NN_out)
        return NN_out

################################################################################

'''
The scorenet learns a flow of measure, organized as a ResNet with Relu activation.
'''
class Scorenetr(nn.Module):
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]

        self.linear1 = nn.Linear(self.dim, net_size[0])
        self.linear2 = nn.Linear(net_size[1], self.dim)
        self.activate = nn.ReLU()

    def forward(self, x):
        NN_out = self.linear1(x)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out

class Scorenetr_t(nn.Module):
    def __init__(self, config, type,device):
        super().__init__()
        self.device = device
        self.dim = config["eqn_config"]["dim"]
        net_size = config["net_config"]["num_hiddens"]

        self.linear1 = nn.Linear(self.dim + 1, net_size[0])
        self.linear2 = nn.Linear(net_size[1], self.dim)
        self.activate = nn.ReLU()
    def forward(self, t, x):
        # Time t formed as an entry
        t_vec = t * torch.ones(x.shape[0],1).to(self.device)
        tx = torch.cat((t_vec,x), dim=-1)
        NN_out = self.linear1(tx)
        NN_out = self.activate(NN_out) + NN_out
        NN_out = self.linear2(NN_out)
        return NN_out
