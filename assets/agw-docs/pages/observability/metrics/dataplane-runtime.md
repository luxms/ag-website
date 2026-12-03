### Асинхронная среда выполнения {#async-runtime}

Эти метрики описывают среду асинхронного выполнения процесса agentgateway. Они доступны при каждом запуске, независимо от трафика.

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_tokio_num_workers` | Gauge | — | Число рабочих потоков асинхронной среды выполнения. |
| `agentgateway_tokio_num_alive_tasks` | Gauge | — | Число активных задач в асинхронной среде выполнения. |
| `agentgateway_tokio_global_queue_depth` | Gauge | — | Число задач в глобальной очереди асинхронной среды выполнения. |

### Память cgroup {#cgroup-memory}

Эти метрики отражают потребление памяти процессом agentgateway по статистике cgroup v2. Они доступны в Linux, в том числе при автономном развёртывании.

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_cgroup_usage` | Gauge | байты | Текущий объём используемой памяти. |
| `agentgateway_cgroup_working_set` | Gauge | байты | Текущий рабочий набор памяти. |
| `agentgateway_cgroup_anon` | Gauge | байты | Текущий объём анонимной памяти. |
| `agentgateway_cgroup_active_anon` | Gauge | байты | Текущий объём активной анонимной памяти. |
| `agentgateway_cgroup_inactive_anon` | Gauge | байты | Текущий объём неактивной анонимной памяти. |
| `agentgateway_cgroup_file` | Gauge | байты | Текущий объём файловой памяти. |
| `agentgateway_cgroup_file_mapped` | Gauge | байты | Текущий объём памяти, занятой отображёнными файлами. |
| `agentgateway_cgroup_active_file` | Gauge | байты | Текущий объём активной файловой памяти. |
| `agentgateway_cgroup_inactive_file` | Gauge | байты | Текущий объём неактивной файловой памяти. |
| `agentgateway_cgroup_shmem` | Gauge | байты | Текущий объём разделяемой памяти. |
| `agentgateway_cgroup_kernel` | Gauge | байты | Текущий объём памяти ядра. |
| `agentgateway_cgroup_kernel_stack` | Gauge | байты | Текущий объём памяти стеков ядра. |
| `agentgateway_cgroup_pagetables` | Gauge | байты | Текущий объём памяти таблиц страниц. |
| `agentgateway_cgroup_percpu` | Gauge | байты | Текущий объём памяти на уровне отдельных процессоров. |
| `agentgateway_cgroup_sock` | Gauge | байты | Текущий объём памяти сокетов. |
| `agentgateway_cgroup_slab` | Gauge | байты | Текущий объём памяти аллокатора slab. |
| `agentgateway_cgroup_slab_reclaimable` | Gauge | байты | Текущий объём освобождаемой памяти slab. |
| `agentgateway_cgroup_slab_unreclaimable` | Gauge | байты | Текущий объём неосвобождаемой памяти slab. |
| `agentgateway_cgroup_pgfault_total` | Counter | — | Общее число страничных исключений cgroup. |
| `agentgateway_cgroup_pgmajfault_total` | Counter | — | Общее число страничных исключений cgroup, требующих ввода-вывода. |
| `agentgateway_cgroup_workingset_refault_anon_total` | Counter | — | Общее число повторных страничных исключений для анонимных страниц рабочего набора. |
| `agentgateway_cgroup_workingset_refault_file_total` | Counter | — | Общее число повторных страничных исключений для файловых страниц рабочего набора. |
| `agentgateway_cgroup_workingset_activate_anon_total` | Counter | — | Общее число активаций анонимных страниц рабочего набора. |
| `agentgateway_cgroup_workingset_activate_file_total` | Counter | — | Общее число активаций файловых страниц рабочего набора. |
| `agentgateway_cgroup_workingset_restore_anon_total` | Counter | — | Общее число восстановлений анонимных страниц рабочего набора. |
| `agentgateway_cgroup_workingset_restore_file_total` | Counter | — | Общее число восстановлений файловых страниц рабочего набора. |

### Память процесса {#process-memory}

Эти метрики отражают потребление памяти процессом agentgateway по данным `/proc/self/smaps`. Они доступны в Linux, в том числе при автономном развёртывании.

| Метрика | Тип | Единица | Описание |
| --- | --- | --- | --- |
| `agentgateway_process_size` | Gauge | байты | Общий объём виртуальной памяти процесса. |
| `agentgateway_process_rss` | Gauge | байты | Объём резидентной памяти (RSS). |
| `agentgateway_process_pss` | Gauge | байты | Пропорциональная доля резидентной памяти (PSS). |
| `agentgateway_process_pss_dirty` | Gauge | байты | Пропорциональная доля изменённых страниц резидентной памяти. |
| `agentgateway_process_shared_clean` | Gauge | байты | Объём неизменённых разделяемых страниц. |
| `agentgateway_process_shared_dirty` | Gauge | байты | Объём изменённых разделяемых страниц. |
| `agentgateway_process_private_clean` | Gauge | байты | Объём неизменённых частных страниц. |
| `agentgateway_process_private_dirty` | Gauge | байты | Объём изменённых частных страниц. |
| `agentgateway_process_referenced` | Gauge | байты | Объём страниц, к которым выполнялось обращение. |
| `agentgateway_process_anonymous` | Gauge | байты | Объём анонимной памяти. |
| `agentgateway_process_lazy_free` | Gauge | байты | Объём страниц, помеченных для отложенного освобождения. |
| `agentgateway_process_anon_huge_pages` | Gauge | байты | Объём анонимных больших страниц. |
| `agentgateway_process_shmem_huge_pages` | Gauge | байты | Объём больших страниц разделяемой памяти. |
| `agentgateway_process_shmem_pmd_mapped` | Gauge | байты | Объём разделяемой памяти, отображённой на уровне PMD. |
| `agentgateway_process_file_pmd_mapped` | Gauge | байты | Объём файловой памяти, отображённой на уровне PMD. |
| `agentgateway_process_shared_hugetlb` | Gauge | байты | Объём разделяемых страниц HugeTLB. |
| `agentgateway_process_private_hugetlb` | Gauge | байты | Объём частных страниц HugeTLB. |
| `agentgateway_process_swap` | Gauge | байты | Объём памяти процесса в области подкачки. |
| `agentgateway_process_swap_pss` | Gauge | байты | Пропорциональная доля памяти процесса в области подкачки. |
| `agentgateway_process_locked` | Gauge | байты | Объём заблокированной в памяти области процесса. |

