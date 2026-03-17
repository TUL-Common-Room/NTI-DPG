package main

import (
	"fmt"
	"log"
	"log/slog"
	"os"
	"sync"
	"time"

	"gopkg.in/yaml.v2"
)

type Config struct {
	Servers int64 `yaml:"servers"`
	Hosts   int64 `yaml:"hosts"`
}

type Host struct {
	id    int
	food  []string
	mutex sync.Mutex
}

func serve(id int, server_queue *sync.WaitGroup, host_queue chan *Host, completed_queue *sync.WaitGroup) {
	defer server_queue.Done()

	for host := range host_queue {
		host.mutex.Lock()

		// 1. Číšník bere jídlo z kuchyně
		slog.Info(fmt.Sprintf("Cisnik %d obsluhuje hosta %d", id, host.id))
		slog.Info(fmt.Sprintf("Cisnik %d bere jidlo z kuchyne", id))
		time.Sleep(100 * time.Millisecond)

		// 2. Číšník servíruje
		slog.Info(fmt.Sprintf("Cisnik %d servíruje pro hosta %d", id, host.id))
		time.Sleep(100 * time.Millisecond)

		food, rest := host.food[0], host.food[1:]
		host.food = rest

		// 4. Host konzumuje
		slog.Info(fmt.Sprintf("Host %d konzumuje jídlo %s", host.id, food))
		time.Sleep(1000 * time.Millisecond)

		// KONTROLA: Je kanál už plný? (len == cap)
		if len(host.food) > 0 {
			// Host ještě nemá vše, vrátíme ho do fronty pro další chod
			host.mutex.Unlock()
			host_queue <- host
		} else {
			// Host má v kanálu všechna 3 jídla (je plno)
			slog.Info(fmt.Sprintf("Host %d dojedl a odchází", host.id))
			host.mutex.Unlock()
			completed_queue.Done()
		}

		// 5. Číšník si jde oddechnout
		slog.Info(fmt.Sprintf("Cisnik %d odpociva", id))
		time.Sleep(500 * time.Millisecond)
	}
}

func main() {
	var cfg Config

	// Read the YAML file
	slog.Info("Cteni konfiguracniho souboru")
	data, err := os.ReadFile("./config.yml")
	if err != nil {
		log.Fatalf("error: %v", err)
	}

	// Parse the YAML data into the struct
	slog.Info("Parsování konfiguracniho souboru")
	err = yaml.Unmarshal(data, &cfg)

	// Terminate if error occured
	if err != nil {
		log.Fatalf("error: %v", err)
	}

	host_queue := make(chan *Host, cfg.Hosts)
	completed_queue := sync.WaitGroup{}
	servers_queue := sync.WaitGroup{}

	// Správná inicializace hostů
	for i := 1; i <= int(cfg.Hosts); i++ {
		h := &Host{
			id:   i,
			food: []string{"polevka", "hlavni chod", "dezert"},
		}

		completed_queue.Add(1)
		host_queue <- h
	}

	// Restaurace najme cisniky
	for i := 1; i <= int(cfg.Servers); i++ {
		servers_queue.Add(1)
		slog.Info(fmt.Sprintf("Restaurace najmula cisnika %d", i))
		go serve(i, &servers_queue, host_queue, &completed_queue)
	}

	completed_queue.Wait()
	close(host_queue)
	servers_queue.Wait()
	slog.Info("Konec simulace restaurace.")
}
