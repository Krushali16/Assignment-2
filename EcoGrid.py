import time

# event class
class EventBus:
    def __init__(self):
        self.listenersRes = {}
    def publish(self, event, data):
        if event in self.listenersRes:
            for h in self.listenersRes[event]:
                h(data)
    def subscribe(self, event, handler):
        self.listenersRes.setdefault(event, []).append(handler)
        
# fitness class
class Fitness:
    def __init__(self):
        self.latencies = []
    def record(self, ms):
        self.latencies.append(ms)
        self.latencies = self.latencies[-100:]
    def check(self):
        avg = sum(self.latencies)/len(self.latencies) if self.latencies else 0
        return avg < 100

# market place class
class Marketplace:
    def __init__(self, bus):
        self.bus = bus
        self.sells = []
        self.buys = []
    def place_order(self, user, type, kwh, price):
        order = {'user': user, 'kwh': kwh, 'price': price}
        if type == 'SELL':
            self.sells.append(order)
        else:
            self.buys.append(order)
        self._match()
    def _match(self):
        for s in self.sells[:]:
            for b in self.buys[:]:
                if b['price'] >= s['price']:
                    amount = min(s['kwh'], b['kwh'])
                    self.bus.publish('TRADE', {
                        'seller': s['user'], 'buyer': b['user'],
                        'kwh': amount, 'total': amount * s['price']
                    })
                    s['kwh'] -= amount
                    b['kwh'] -= amount
        self.sells = [s for s in self.sells if s['kwh'] > 0]
        self.buys = [b for b in self.buys if b['kwh'] > 0]

# smart meter class
class SmartMeter:
    def __init__(self, bus):
        self.bus = bus
    def ingest(self, household, generation, consumption):
        net = generation - consumption
        if net > 0:
            self.bus.publish('SURPLUS', {'producer': household, 'surplus': net})

# Financial class
class Financial:
    def __init__(self, bus):
        self.balances = {}
        bus.subscribe('TRADE', self.settle)
    def add(self, user, amount):
        self.balances[user] = self.balances.get(user, 0) + amount
    def settle(self, trade):
        buyer, seller, total = trade['buyer'], trade['seller'], trade['total']
        if self.balances.get(buyer, 0) >= total:
            self.balances[buyer] -= total
            self.balances[seller] = self.balances.get(seller, 0) + total
            print(f"  --> ${total} from {buyer} to {seller}")

print("EcoGrid Energy: \n")

bus = EventBus()
market = Marketplace(bus)
meter = SmartMeter(bus)
financial = Financial(bus)
fitness = Fitness()

# Setup wallets
financial.add('Joe', 100)
financial.add('John', 0)
financial.add('Smith', 50)

# Place orders
market.place_order('John', 'SELL', 50, 0.25)
market.place_order('Joe', 'BUY', 30, 0.30)
market.place_order('Smith', 'BUY', 20, 0.28)

# Simulate IoT data
for i in range(3):
    start = time.time()
    meter.ingest('Bob', generation=4.5, consumption=1.2)
    fitness.record((time.time() - start) * 1000)
    print(f"  IoT reading {i+1}: {fitness.latencies[-1]:.2f}ms")

# Results
print(f"\nHealth Check: {'PASS' if fitness.check() else 'FAIL'} (avg {sum(fitness.latencies)/len(fitness.latencies):.1f}ms)")
print(f"\nBalances: Joe=${financial.balances['Joe']}, John=${financial.balances['John']}, Smith=${financial.balances['Smith']}")