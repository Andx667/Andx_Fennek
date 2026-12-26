[ComponentEditorProps(category: "Andx/Fennek", description: "Ground sensor stations (BoSA) carried by the vehicle, and their reports")]
class Andx_FennekGroundSensorStoreComponentClass : ScriptComponentClass
{
}

//! One station outside, in a saved game
class Andx_FennekSavedStation
{
	int m_iNumber;
	vector m_vPosition;
	float m_fYaw;
}

//! Vehicle side of the ground sensors: hands the stations out, takes them back and receives their reports.
class Andx_FennekGroundSensorStoreComponent : ScriptComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Station", params: "et")]
	protected ResourceName m_sStationPrefab;

	[Attribute(defvalue: "0", desc: "Stations on board (assumption, only one set per patrol of two vehicles is published)")]
	protected int m_iStations;

	[Attribute(defvalue: "0 0.7 -3", uiwidget: UIWidgets.Coords, desc: "Where the stations are taken out and put back")]
	protected vector m_vStowage;

	[RplProp()]
	protected int m_iOut; // one bit for every station that is not on board

	[RplProp(onRplName: "OnReport")]
	protected string m_sReports; // newest line last

	protected ref array<IEntity> m_aStations = {}; // server only, index = number - 1

	static const int MAX_REPORTS = 6;
	static const float STOW_DISTANCE = 4;
	static const float HINT_DURATION = 12;
	protected static const int CHECK_INTERVAL = 2000; // ms

	//------------------------------------------------------------------------------------------------
	int GetStationCount()
	{
		return m_iStations;
	}

	//------------------------------------------------------------------------------------------------
	int GetStationsOnBoard()
	{
		int count;
		for (int i = 0; i < m_iStations; i++)
		{
			if (!(m_iOut & (1 << i)))
				count++;
		}

		return count;
	}

	//------------------------------------------------------------------------------------------------
	bool HasReports()
	{
		return !m_sReports.IsEmpty();
	}

	//------------------------------------------------------------------------------------------------
	bool IsNear(IEntity station)
	{
		return vector.Distance(station.GetOrigin(), GetOwner().CoordToParent(m_vStowage)) < STOW_DISTANCE;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: puts a station on the ground outside
	protected Andx_FennekGroundSensorComponent SpawnStation(int index, vector position, float yaw)
	{
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		Resource prefab = Resource.Load(m_sStationPrefab);
		if (!rpl || !prefab.IsValid())
			return null;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = position;
		IEntity entity = GetGame().SpawnEntityPrefab(prefab, GetOwner().GetWorld(), params);
		if (!entity)
			return null;

		Andx_FennekGroundSensorComponent station = Andx_FennekGroundSensorComponent.Cast(entity.FindComponent(Andx_FennekGroundSensorComponent));
		if (!station)
			return null;

		station.SetNumber(index + 1);
		station.Setup(rpl.Id(), position, yaw);
		while (m_aStations.Count() <= index)
		{
			m_aStations.Insert(null);
		}

		m_aStations[index] = entity;
		m_iOut |= 1 << index;
		Replication.BumpMe();
		return station;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: gives the next station into the hands of the user
	void TakeOut(IEntity user)
	{
		if (Andx_FennekCarriedComponent.IsCarrying(user))
			return;

		for (int i = 0; i < m_iStations; i++)
		{
			if (m_iOut & (1 << i))
				continue;

			Andx_FennekGroundSensorComponent station = SpawnStation(i, user.GetOrigin(), user.GetYawPitchRoll()[0]);
			if (station)
				station.PickUp(user);

			return;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void PutBack(Andx_FennekGroundSensorComponent station)
	{
		if (!station || station.GetStore() != this || !IsNear(station.GetOwner()))
			return;

		m_iOut &= ~(1 << (station.GetNumber() - 1));
		m_aStations[station.GetNumber() - 1] = null;
		Replication.BumpMe();
		RplComponent.DeleteRplEntity(station.GetOwner(), false);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void AddReport(string line)
	{
		array<string> lines = {};
		m_sReports.Split("\n", lines, true);
		lines.Insert(line);
		while (lines.Count() > MAX_REPORTS)
		{
			lines.RemoveOrdered(0);
		}

		m_sReports = SCR_StringHelper.Join("\n", lines);
		Replication.BumpMe();
		OnReport();
	}

	//------------------------------------------------------------------------------------------------
	//! Every machine: the crew sees a new report at once
	protected void OnReport()
	{
		IEntity player = SCR_PlayerController.GetLocalControlledEntity();
		if (!player || CompartmentAccessComponent.GetVehicleIn(player) != GetOwner())
			return;

		array<string> lines = {};
		m_sReports.Split("\n", lines, true);
		if (!lines.IsEmpty())
			SCR_HintManagerComponent.ShowCustomHint(Format(lines[lines.Count() - 1]), "Ground sensor", HINT_DURATION);
	}

	//------------------------------------------------------------------------------------------------
	//! \return all kept reports, newest first, in the language of this machine
	string GetReportText()
	{
		array<string> lines = {};
		m_sReports.Split("\n", lines, true);
		string text;
		for (int i = lines.Count() - 1; i >= 0; i--)
		{
			text += Format(lines[i]);
			if (i > 0)
				text += "<br/><br/>";
		}

		return text;
	}

	//------------------------------------------------------------------------------------------------
	//! Every player reads the vehicle names in their own language, so they are translated here
	protected string Format(string line)
	{
		array<string> f = {};
		line.Split("|", f, false);
		if (f.Count() < 7)
			return line;

		array<string> types = {};
		f[6].Split(";", types, true);
		string names;
		foreach (int i, string type : types)
		{
			array<string> pair = {};
			type.Split("=", pair, true);
			if (i > 0)
				names += ", ";

			if (pair.Count() == 2)
				names += pair[1] + " x " + WidgetManager.Translate(pair[0]);
		}

		string moving = "1 vehicle";
		if (f[3] != "1")
			moving = f[3] + " vehicles";

		return f[0] + "  Sensor " + f[1] + ", grid " + f[2] + "<br/>" + moving + " heading " + f[5] + ", " + f[4] + " km/h<br/>" + names;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: stations that stand outside, for saved games. A carried one counts as put down where its carrier is
	void GetStationsOutside(notnull array<ref Andx_FennekSavedStation> stations)
	{
		foreach (int i, IEntity entity : m_aStations)
		{
			if (!entity)
				continue;

			Andx_FennekSavedStation saved = new Andx_FennekSavedStation();
			saved.m_iNumber = i + 1;
			saved.m_vPosition = entity.GetOrigin();
			saved.m_fYaw = entity.GetYawPitchRoll()[0];
			stations.Insert(saved);
		}
	}

	//------------------------------------------------------------------------------------------------
	string GetReports()
	{
		return m_sReports;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: puts the stations of a saved game back where they stood
	void Restore(notnull array<ref Andx_FennekSavedStation> stations, string reports)
	{
		m_sReports = reports;
		foreach (Andx_FennekSavedStation saved : stations)
		{
			int i = saved.m_iNumber - 1;
			if (i < 0 || i >= m_iStations || (m_iOut & (1 << i)))
				continue;

			SpawnStation(i, saved.m_vPosition, saved.m_fYaw);
		}

		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: a station that somebody has deleted, for example a Game Master, is on board again
	protected void FindLost()
	{
		for (int i = 0; i < m_iStations; i++)
		{
			if (!(m_iOut & (1 << i)) || (i < m_aStations.Count() && m_aStations[i]))
				continue;

			m_iOut &= ~(1 << i);
			Replication.BumpMe();
		}
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(FindLost, CHECK_INTERVAL, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(FindLost);

		if (Replication.IsServer())
		{
			foreach (IEntity station : m_aStations)
			{
				if (station)
					RplComponent.DeleteRplEntity(station, false);
			}
		}

		super.OnDelete(owner);
	}
}

//! At the rear of the vehicle: take a station out, or put back the one that is carried.
class Andx_FennekGroundSensorStoreAction : ScriptedUserAction
{
	protected Andx_FennekGroundSensorStoreComponent m_Store;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Store = Andx_FennekGroundSensorStoreComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekGroundSensorStoreComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Store && m_Store.GetStationCount() > 0 && !Andx_FennekPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!m_Store)
			return false;

		if (m_Store.GetStationsOnBoard() == 0)
		{
			SetCannotPerformReason("All stations are out");
			return false;
		}

		if (Andx_FennekCarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(Andx_FennekCarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Store && Replication.IsServer())
			m_Store.TakeOut(pUserEntity);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Store)
			outName = string.Format("Take out ground sensor (%1 of %2 on board)", m_Store.GetStationsOnBoard(), m_Store.GetStationCount());

		return true;
	}
}

//! On the station: put it back into its vehicle.
class Andx_FennekGroundSensorStowAction : ScriptedUserAction
{
	protected Andx_FennekGroundSensorComponent m_Station;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Station = Andx_FennekGroundSensorComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekGroundSensorComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (!m_Station || (m_Station.GetCarrier() && m_Station.GetCarrier() != user))
			return false;

		Andx_FennekGroundSensorStoreComponent store = m_Station.GetStore();
		return store && store.IsNear(m_Station.GetOwner()) && !Andx_FennekPartComponent.IsWreck(store.GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Station || !Replication.IsServer())
			return;

		Andx_FennekGroundSensorStoreComponent store = m_Station.GetStore();
		if (store)
			store.PutBack(m_Station);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = "Put ground sensor back into the vehicle";
		return true;
	}
}

//! Reads the last reports, from the seats and at the rear. Only for the player who asks.
class Andx_FennekGroundSensorReadAction : ScriptedUserAction
{
	protected Andx_FennekGroundSensorStoreComponent m_Store;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Store = Andx_FennekGroundSensorStoreComponent.Cast(pOwnerEntity.FindComponent(Andx_FennekGroundSensorStoreComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Store && m_Store.HasReports();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Store)
			SCR_HintManagerComponent.ShowCustomHint(m_Store.GetReportText(), "Ground sensor reports", Andx_FennekGroundSensorStoreComponent.HINT_DURATION * 2);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = "Read ground sensor reports";
		return true;
	}
}
